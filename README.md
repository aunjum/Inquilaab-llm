# Bangladesh LLM Project

A small language model trained on Bangladesh history and politics from local PDF sources.

## Setup
1. Activate venv: `source myenv/bin/activate` (macOS/Linux) or `myenv\Scripts\activate` (Windows).
2. Install dependencies: `pip install -r requirements.txt`.

## Usage Pipeline
1. Place PDFs in `data/pdfs/`.
2. Extract: `python src/extract_data.py`
3. Clean: `python src/clean_data.py`
4. Train tokenizer: `python src/train_tokenizer.py`
5. Train model: `python src/train.py`
6. Generate text: `python src/inference.py`

## Notes
- Ensure GPU for faster training.
- Customize scripts as needed.

For OCR (especially Bangla), install Tesseract OS-level: On Ubuntu: sudo apt install tesseract-ocr tesseract-ocr-ben (for Bangla). On Windows/macOS, follow pytesseract docs. Set pytesseract.pytesseract.tesseract_cmd if needed (e.g., to '/usr/bin/tesseract').