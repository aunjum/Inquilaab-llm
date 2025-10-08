import re
from tqdm import tqdm

def clean_text(input_file, output_file):
    """
    Cleans raw text: normalizes spaces, removes special characters and cid artifacts, preserves Bangla.
    """
    with open(input_file, 'r', encoding='utf-8', errors='ignore') as f:
        text = f.read()
    
    # Remove cid artifacts (e.g., cid915)
    text = re.sub(r'cid\d+', '', text)
    
    # Normalize whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Keep alphanumeric, Bangla Unicode (U+0980–U+09FF), and basic punctuation
    text = re.sub(r'[^\w\s.,!?ঀ-৿]', '', text)
    
    # Remove extra spaces around punctuation
    text = re.sub(r'\s([.,!?])', r'\1', text)
    
    # Trim and ensure single spaces
    text = ' '.join(text.split())
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(text)
    
    print(f"Cleaning complete. Saved to {output_file}")

# Usage example
if __name__ == "__main__":
    input_file = "../data/raw_text.txt"
    output_file = "../data/cleaned_text.txt"
    clean_text(input_file, output_file)