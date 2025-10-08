import os
import io  # Add missing import
import fitz  # PyMuPDF - better PDF handling, no Poppler needed
from tqdm import tqdm
import pytesseract
from PIL import Image
from docx import Document

def extract_text_from_files(input_folder, output_file):
    """
    Extracts text from mixed files using PyMuPDF (better than pdfplumber).
    Falls back to OCR for corrupted/scanned PDFs.
    """
    all_text = ""
    supported_extensions = ['.pdf', '.txt', '.doc', '.docx', '.jpg', '.jpeg', '.png', '.gif', '.bmp']
    files = [f for f in os.listdir(input_folder) if os.path.splitext(f)[1].lower() in supported_extensions]
    
    for filename in tqdm(files, desc="Extracting files"):
        file_path = os.path.join(input_folder, filename)
        try:
            ext = os.path.splitext(filename)[1].lower()
            
            if ext == '.pdf':
                print(f"\nExtracting PDF: {filename}...")
                text_extracted = False
                extracted_text = ""
                
                # Try text extraction with PyMuPDF (better than pdfplumber)
                try:
                    doc = fitz.open(file_path)
                    for page_num in range(len(doc)):
                        page = doc[page_num]
                        page_text = page.get_text("text")
                        if page_text:
                            extracted_text += page_text + "\n\n"
                    doc.close()
                    
                    # Check for CID corruption
                    if extracted_text and 'cid' not in extracted_text.lower()[:1000]:
                        all_text += extracted_text
                        text_extracted = True
                        print(f"  ✓ Text extraction successful ({len(extracted_text)} chars)")
                    else:
                        print(f"  ⚠ Text appears corrupted (CID codes detected)")
                except Exception as e:
                    print(f"  ⚠ Text extraction failed: {e}")
                
                # Use OCR if text extraction failed
                if not text_extracted:
                    print(f"  🔄 Converting to images for OCR...")
                    try:
                        doc = fitz.open(file_path)
                        total_pages = len(doc)
                        print(f"  📄 Processing {total_pages} pages...")
                        
                        for page_num in range(total_pages):
                            print(f"    Page {page_num + 1}/{total_pages}...", end=' ')
                            page = doc[page_num]
                            
                            # Convert page to image (high quality)
                            pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))  # 2x zoom = ~200 DPI
                            img_data = pix.tobytes("png")
                            
                            # OCR with Tesseract
                            img = Image.open(io.BytesIO(img_data))
                            page_text = pytesseract.image_to_string(img, lang='ben+eng')
                            all_text += page_text + "\n\n"
                            print("✓")
                        
                        doc.close()
                        print(f"  ✅ OCR complete!")
                        
                    except Exception as ocr_error:
                        print(f"\n  ❌ OCR failed: {ocr_error}")
                        print(f"\n  💡 Make sure Tesseract is installed:")
                        print(f"     Download: https://github.com/UB-Mannheim/tesseract/wiki")
                        print(f"     With Bangla: Download ben.traineddata to tessdata folder")
            
            elif ext == '.txt':
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    all_text += f.read() + "\n\n"
            
            elif ext in ['.doc', '.docx']:
                doc = Document(file_path)
                all_text += "\n\n".join([para.text for para in doc.paragraphs]) + "\n\n"
            
            elif ext in ['.jpg', '.jpeg', '.png', '.gif', '.bmp']:
                print(f"Using OCR for image: {filename}")
                img = Image.open(file_path)
                all_text += pytesseract.image_to_string(img, lang='ben+eng') + "\n\n"
            
        except Exception as e:
            print(f"❌ Error extracting {filename}: {e}")
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(all_text)
    
    print(f"\n✅ Extraction complete. Saved to {output_file}")
    print(f"📊 Total characters: {len(all_text)}")

# Usage example
if __name__ == "__main__":
    input_folder = "../data/input_files"
    output_file = "../data/raw_text.txt"
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    extract_text_from_files(input_folder, output_file)

