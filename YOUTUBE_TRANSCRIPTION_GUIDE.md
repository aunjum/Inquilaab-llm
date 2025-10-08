# 🎥 YouTube Transcription Fix Guide

## 🚨 Current Issues:

1. ✅ **FIXED**: `YouTubeTranscriptApi` API usage corrected
2. ⚠️  **pytube HTTP 400**: YouTube blocks pytube requests
3. ✅ **SOLUTION**: Using `yt-dlp` (much more reliable)

---

## 🔧 Quick Fix

### Step 1: Install yt-dlp
```bash
pip install yt-dlp
```

### Step 2: Install FFmpeg (Required for audio extraction)

**Download FFmpeg for Windows:**
- https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip

**Installation:**
1. Extract to: `C:\ffmpeg\`
2. Add to PATH: `C:\ffmpeg\bin\`
3. Verify: `ffmpeg -version`

**OR Quick Install with Chocolatey:**
```bash
choco install ffmpeg
```

---

### Step 3: Run Transcription
```bash
python transcribe_youtube.py
```

---

## 📋 What the Script Does:

1. **Reads `link.txt`** in project root
2. **Tries to fetch existing transcript** from YouTube (fastest)
3. **If no transcript available**: Downloads audio with yt-dlp
4. **Transcribes audio** using Whisper/WhisperX
5. **Saves to**: `data/input_files/transcript_[video_id].txt`

---

## 🎯 Supported URL Formats:

```
https://www.youtube.com/watch?v=VIDEO_ID
https://youtu.be/VIDEO_ID
https://youtu.be/VIDEO_ID?si=TRACKING_ID
1. https://youtu.be/VIDEO_ID
# https://youtu.be/VIDEO_ID (commented - skipped)
```

---

## ⚡ Performance Tips:

### Option 1: Use Existing Transcripts (Fastest)
- YouTube auto-generates English transcripts for most videos
- Script will use these if available (instant!)

### Option 2: Whisper Transcription (Slower)
- Only runs if no transcript exists
- CPU: ~1 minute per 5 minutes of audio
- GPU: ~10 seconds per 5 minutes of audio

### Option 3: WhisperX with Diarization (Best Quality)
- Requires HuggingFace token
- Creates `.env` file:
  ```
  HF_TOKEN=your_token_here
  ```
- Get token: https://huggingface.co/settings/tokens

---

## 🐛 Troubleshooting

### Error: "yt-dlp not found"
```bash
pip install yt-dlp
```

### Error: "ffmpeg not found"
```bash
# Download and add to PATH
# https://www.gyan.dev/ffmpeg/builds/
```

### Error: "Postprocessing failed"
```bash
# Install ffmpeg first
ffmpeg -version
```

### Error: "Video unavailable"
```bash
# Check if video is:
- Private/unlisted
- Region-restricted
- Age-restricted
```

### No Transcript Available
```bash
# If YouTube doesn't have auto-captions:
- Script will download audio
- Transcribe with Whisper
- Takes longer but works!
```

---

## 📦 Alternative: Manual Transcript Download

If automated script fails:

1. **Go to YouTube video**
2. **Click "..." → Show transcript**
3. **Copy all text**
4. **Save to**: `data/input_files/manual_transcript.txt`

---

## 🚀 Example Workflow

```bash
# 1. Add YouTube links to link.txt
echo "https://youtu.be/VIDEO_ID1" > link.txt
echo "https://youtu.be/VIDEO_ID2" >> link.txt

# 2. Run transcription
python transcribe_youtube.py

# 3. Check output
dir data\input_files\transcript_*.txt

# 4. Extract all text for training
python run.py --stage extract --device cpu
```

---

## 📊 Expected Output

```
🚀 Starting YouTube Transcription Script...
📄 Reading links from: link.txt
📋 Found 2 line(s) in link.txt

🎬 Processing: https://youtu.be/VIDEO_ID1
   Video ID: VIDEO_ID1
   ✅ Found existing transcript!
   ✅ Saved to data/input_files/transcript_VIDEO_ID1.txt

🎬 Processing: https://youtu.be/VIDEO_ID2
   Video ID: VIDEO_ID2
   No available transcript
   ⚠️ Downloading audio...
   ✅ Audio downloaded
   🎤 Transcribing with Whisper...
   ✅ Saved to data/input_files/transcript_VIDEO_ID2.txt

✅ All videos processed!
```

---

Good luck! 🎉

