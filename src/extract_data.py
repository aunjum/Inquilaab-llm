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
                # Try text extraction first
                with pdfplumber.open(file_path) as pdf:
                    page_texts = [page.extract_text() for page in pdf.pages if page.extract_text()]
                    if page_texts and any(page_texts):  # Check if any text was extracted
                        all_text += "\n\n".join(page_texts) + "\n\n"
                    else:
                        # Fallback to OCR with Bangla
                        print(f"Using OCR for scanned PDF: {filename}")
                        images = convert_from_path(file_path)
                        for img in images:
                            all_text += pytesseract.image_to_string(img, lang='ben') + "\n\n"
            
            elif ext == '.txt':
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    all_text += f.read() + "\n\n"
            
            elif ext in ['.doc', '.docx']:
                doc = Document(file_path)
                all_text += "\n\n".join([para.text for para in doc.paragraphs]) + "\n\n"
            
            elif ext in ['.jpg', '.jpeg', '.png', '.gif', '.bmp']:
                img = Image.open(file_path)
                all_text += pytesseract.image_to_string(img, lang='ben') + "\n\n"
            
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