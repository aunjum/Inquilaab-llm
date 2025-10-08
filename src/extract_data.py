import os
import pdfplumber
from tqdm import tqdm
import pytesseract
from pdf2image import convert_from_path
from docx import Document
from PIL import Image

def extract_text_from_files(input_folder, output_file):
    """
    Extracts text from mixed files in the given folder (PDFs, TXT, images, DOC/DOCX) and saves to a single text file.
    Uses OCR with Bangla support for image-based PDFs or images.
    """
    all_text = ""
    supported_extensions = ['.pdf', '.txt', '.doc', '.docx', '.jpg', '.jpeg', '.png', '.gif', '.bmp']
    files = [f for f in os.listdir(input_folder) if os.path.splitext(f)[1].lower() in supported_extensions]
    
    for filename in tqdm(files, desc="Extracting files"):
        file_path = os.path.join(input_folder, filename)
        try:
            ext = os.path.splitext(filename)[1].lower()
            
            if ext == '.pdf':
                # Check if text extraction contains CID codes (corrupted)
                print(f"Extracting PDF: {filename}...")
                text_extracted = False
                
                with pdfplumber.open(file_path) as pdf:
                    page_texts = [page.extract_text() for page in pdf.pages if page.extract_text()]
                    if page_texts:
                        sample_text = "".join(page_texts[:2])  # Check first 2 pages
                        # Check for CID codes or excessive corruption
                        if 'cid:' not in sample_text.lower() and '(cid' not in sample_text.lower():
                            all_text += "\n\n".join(page_texts) + "\n\n"
                            text_extracted = True
                            print(f"  ✓ Text extraction successful")
                
                # Use OCR if text extraction failed or was corrupted
                if not text_extracted:
                    print(f"  ⚠ Text corrupted, using OCR with Bangla+English...")
                    try:
                        # Try with poppler_path if on Windows
                        poppler_path = r"C:\Program Files\poppler\Library\bin"
                        if os.path.exists(poppler_path):
                            images = convert_from_path(file_path, dpi=300, poppler_path=poppler_path)
                        else:
                            # Try without path (assumes poppler in PATH)
                            images = convert_from_path(file_path, dpi=300)
                        
                        for i, img in enumerate(images):
                            print(f"    Processing page {i+1}/{len(images)}...")
                            # Use both Bangla and English OCR
                            all_text += pytesseract.image_to_string(img, lang='ben+eng') + "\n\n"
                        print(f"  ✓ OCR extraction complete")
                    except Exception as ocr_error:
                        print(f"  ❌ OCR failed: {ocr_error}")
                        print(f"  💡 Install Poppler: https://github.com/oschwartz10612/poppler-windows/releases/")
                        print(f"     Extract to: C:\\Program Files\\poppler\\")
                        raise
            
            elif ext == '.txt':
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    all_text += f.read() + "\n\n"
            
            elif ext in ['.doc', '.docx']:
                doc = Document(file_path)
                all_text += "\n\n".join([para.text for para in doc.paragraphs]) + "\n\n"
            
            elif ext in ['.jpg', '.jpeg', '.png', '.gif', '.bmp']:
                print(f"Using OCR for image: {filename}")
                img = Image.open(file_path)
                # Use both Bangla and English for better results
                all_text += pytesseract.image_to_string(img, lang='ben+eng') + "\n\n"
            
        except Exception as e:
            print(f"Error extracting {filename}: {e}")
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(all_text)
    
    print(f"Extraction complete. Saved to {output_file}")

# Usage example
if __name__ == "__main__":
    input_folder = "../data/input_files"
    output_file = "../data/raw_text.txt"
    os.makedirs(os.path.dirname(input_folder), exist_ok=True)
    extract_text_from_files(input_folder, output_file)