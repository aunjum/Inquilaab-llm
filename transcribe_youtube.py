import os
import re
import tempfile
import shutil
from pathlib import Path
from youtube_transcript_api import YouTubeTranscriptApi
from pytube import YouTube
import whisperx
import torch
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def extract_video_id(url):
    """Extract video ID from YouTube URL."""
    match = re.search(r'(?:v=|\/)([0-9A-Za-z_-]{11}).*', url)
    return match.group(1) if match else None

def get_transcript(video_id, languages=['en', 'bn']):
    """Try to fetch existing transcript using YouTubeTranscriptApi."""
    try:
        # Correct API usage
        transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)
        
        # Try to get transcript in preferred languages
        try:
            transcript = transcript_list.find_transcript(languages)
            return ' '.join([entry['text'] for entry in transcript.fetch()])
        except:
            # If preferred languages not available, get any available transcript
            transcript = transcript_list.find_generated_transcript(['en'])
            return ' '.join([entry['text'] for entry in transcript.fetch()])
            
    except Exception as e:
        print(f"   No available transcript: {str(e)[:100]}")
        return None

def download_audio(url, temp_dir):
    """Download audio using yt-dlp (more reliable than pytube)."""
    try:
        import yt_dlp
        
        output_template = str(Path(temp_dir) / '%(id)s.%(ext)s')
        
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': output_template,
            'quiet': False,
            'no_warnings': False,
            'extract_audio': True,
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }],
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            video_id = info.get('id', 'audio')
            audio_file = Path(temp_dir) / f"{video_id}.mp3"
            
            if audio_file.exists():
                print(f"   ✅ Audio downloaded: {audio_file}")
                return str(audio_file)
            else:
                print(f"   ❌ Audio file not found after download")
                return None
                
    except ImportError:
        print("   ⚠️  yt-dlp not found, trying pytube...")
        # Fallback to pytube
        try:
            from pytube import YouTube
            yt = YouTube(url)
            audio_stream = yt.streams.filter(only_audio=True).first()
            if audio_stream:
                audio_path = audio_stream.download(output_path=temp_dir)
                print(f"   ✅ Audio downloaded with pytube: {audio_path}")
                return audio_path
            else:
                print(f"   ❌ No audio stream available")
                return None
        except Exception as e:
            print(f"   ❌ Pytube failed: {e}")
            return None
            
    except Exception as e:
        print(f"   ❌ Download error: {e}")
        return None

def transcribe_with_whisperx(audio_path, hf_token):
    """Transcribe with WhisperX including speaker diarization."""
    device = "cuda" if torch.cuda.is_available() else "cpu"
    batch_size = 16  # Adjust based on device
    compute_type = "float16" if device == "cuda" else "int8"  # For CPU efficiency

    # Load audio
    audio = whisperx.load_audio(audio_path)

    # 1. Transcribe with original whisper (batched)
    model = whisperx.load_model("large-v3", device, compute_type=compute_type)
    result = model.transcribe(audio, batch_size=batch_size)
    print(f"Transcribed with {result['language']} language.")

    # 2. Align whisper output
    model_a, metadata = whisperx.load_align_model(language_code=result["language"], device=device)
    result = whisperx.align(result["segments"], model_a, metadata, audio, device, return_char_alignments=False)

    # 3. Assign speaker labels
    diarize_model = whisperx.DiarizationPipeline(
        use_auth_token=hf_token, device=device, min_speakers=1, max_speakers=2
    )
    diarize_segments = diarize_model(audio)

    # Assign speakers to segments
    result = whisperx.assign_word_speakers(diarize_segments, result)

    # Format transcript with speakers
    transcript_text = ""
    for segment in result["segments"]:
        speaker = segment.get("speaker", "Unknown")
        text = segment.get("text", "")
        transcript_text += f"SPEAKER_{speaker}: {text}\n\n"

    return transcript_text.strip()

def main():
    print("🚀 Starting YouTube Transcription Script...")
    
    # Paths - script is in project root
    root_dir = Path(__file__).parent  # Changed from parent.parent
    link_file = root_dir / "link.txt"
    input_files_dir = root_dir / "data" / "input_files"
    input_files_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"📂 Root directory: {root_dir}")
    print(f"📄 Looking for link.txt at: {link_file}")
    print(f"💾 Output directory: {input_files_dir}")

    # HF Token from .env
    hf_token = os.getenv("HF_TOKEN")
    if not hf_token:
        print("Warning: HF_TOKEN not found in .env. Diarization will be skipped.")

    # Read links
    if not link_file.exists():
        print(f"❌ link.txt not found in {root_dir}")
        return
    
    print(f"📄 Reading links from: {link_file}")
    
    with open(link_file, "r", encoding="utf-8") as f:
        lines = f.readlines()
    
    print(f"📋 Found {len(lines)} line(s) in link.txt")
    
    if not lines:
        print("⚠️  link.txt is empty!")
        return

    # Create temp dir
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)

        for line in lines:
            line = line.strip()
            
            # Skip empty lines or comments
            if not line or line.startswith("#"):
                continue
            
            # Extract URL from line (handles numbered lists like "1. http...")
            if "http" not in line:
                continue
            
            # Extract the URL part
            url = line
            if not line.startswith("http"):
                # Handle numbered lists: "1. https://..." or "1.https://..."
                url = "http" + line.split("http", 1)[1] if "http" in line else line
            
            # Ensure it starts with https
            if not url.startswith("http"):
                url = "https://" + url
                
            video_id = extract_video_id(url)
            if not video_id:
                print(f"❌ Could not extract video ID from {url}")
                continue

            print(f"\n🎬 Processing: {url}")
            print(f"   Video ID: {video_id}")

            # Try existing transcript first
            transcript = get_transcript(video_id)
            if transcript:
                output_file = input_files_dir / f"transcript_{video_id}.txt"
                with open(output_file, "w", encoding="utf-8") as f:
                    f.write(transcript)
                print(f"✅ Saved existing transcript to {output_file}")
                continue

            print(f"⚠️  No existing transcript found. Downloading audio...")
            
            # Download and transcribe
            audio_path = download_audio(url, temp_path)
            if not audio_path:
                print(f"❌ Failed to download audio")
                continue

            print(f"🎤 Transcribing audio...")
            
            try:
                if hf_token:
                    transcript = transcribe_with_whisperx(audio_path, hf_token)
                else:
                    # Fallback to basic Whisper
                    import whisper
                    model = whisper.load_model("base")
                    result = model.transcribe(audio_path)
                    transcript = result["text"]

                output_file = input_files_dir / f"transcript_{video_id}.txt"
                with open(output_file, "w", encoding="utf-8") as f:
                    f.write(transcript)
                print(f"Saved transcribed text to {output_file}")
            except Exception as e:
                print(f"Error transcribing {audio_path}: {e}")
            finally:
                # Remove temp audio file
                if os.path.exists(audio_path):
                    os.remove(audio_path)

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()