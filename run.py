import argparse
import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from src.extract_data import extract_text_from_files  # Updated function name
from src.clean_data import clean_text
from src.train_tokenizer import train_tokenizer
from src.train import train_model
from src.inference import generate_text
from src.monitor import print_metrics  # For metrics

def main():
    parser = argparse.ArgumentParser(description="Bangladesh LLM Pipeline")
    parser.add_argument("--stage", choices=["all", "extract", "clean", "tokenize", "train", "infer"],
                        default="all", help="Pipeline stage to run (default: all)")
    parser.add_argument("--input_folder", default="data/input_files", help="Folder containing mixed input files (PDFs, TXT, images, DOC/DOCX)")
    parser.add_argument("--raw_text", default="data/raw_text.txt", help="Output for raw extracted text")
    parser.add_argument("--cleaned_text", default="data/cleaned_text.txt", help="Output for cleaned text")
    parser.add_argument("--tokenizer_path", default="models/bangladesh_tokenizer.json", help="Output for tokenizer")
    parser.add_argument("--model_path", default="models/small_bangladesh_llm.pth", help="Output for trained model")
    parser.add_argument("--prompt", default="The history of Bangladesh", help="Prompt for inference")
    parser.add_argument("--epochs", type=int, default=10, help="Number of training epochs")
    parser.add_argument("--device", choices=["cpu", "gpu"], default="cpu", help="Device to use (cpu or gpu; auto-falls back if gpu unavailable)")
    args = parser.parse_args()

    # Ensure directories exist
    os.makedirs(args.input_folder, exist_ok=True)
    os.makedirs(os.path.dirname(args.tokenizer_path), exist_ok=True)
    os.makedirs(os.path.dirname(args.model_path), exist_ok=True)
    os.makedirs(os.path.dirname(args.cleaned_text), exist_ok=True)

    if args.stage in ["all", "extract"]:
        if not os.listdir(args.input_folder):
            print(f"Error: No files found in {args.input_folder}. Please add files.")
            return
        if os.path.exists(args.raw_text) and os.path.getsize(args.raw_text) > 0:
            print(f"Raw text file {args.raw_text} already exists. Skipping extraction.")
        else:
            print_metrics("Pre-extraction")
            print("Starting file text extraction...")
            extract_text_from_files(args.input_folder, args.raw_text)
            print_metrics("Post-extraction")

    if args.stage in ["all", "clean"]:
        if not os.path.exists(args.raw_text):
            print(f"Error: Raw text file {args.raw_text} not found. Run extraction first.")
            return
        if os.path.exists(args.cleaned_text) and os.path.getsize(args.cleaned_text) > 0:
            print(f"Cleaned text file {args.cleaned_text} already exists. Skipping cleaning.")
        else:
            print_metrics("Pre-cleaning")
            print("Starting text cleaning...")
            clean_text(args.raw_text, args.cleaned_text)
            print_metrics("Post-cleaning")

    if args.stage in ["all", "tokenize"]:
        if not os.path.exists(args.cleaned_text):
            print(f"Error: Cleaned text file {args.cleaned_text} not found. Run cleaning first.")
            return
        if os.path.exists(args.tokenizer_path):
            print(f"Tokenizer file {args.tokenizer_path} already exists. Skipping tokenizer training.")
        else:
            print_metrics("Pre-tokenizer training")
            print("Starting tokenizer training...")
            train_tokenizer(args.cleaned_text, args.tokenizer_path)
            print_metrics("Post-tokenizer training")

    if args.stage in ["all", "train"]:
        if not os.path.exists(args.cleaned_text) or not os.path.exists(args.tokenizer_path):
            print(f"Error: Missing {args.cleaned_text} or {args.tokenizer_path}. Run previous steps.")
            return
        if os.path.exists(args.model_path):
            print(f"Model file {args.model_path} already exists. Skipping training.")
        else:
            print("Starting model training...")
            train_model(args.cleaned_text, args.tokenizer_path, args.model_path, epochs=args.epochs, device=args.device)

    if args.stage in ["all", "infer"]:
        if not os.path.exists(args.model_path) or not os.path.exists(args.tokenizer_path):
            print(f"Error: Missing {args.model_path} or {args.tokenizer_path}. Run previous steps.")
            return
        print_metrics("Pre-inference")
        print("Starting inference...")
        generated_text = generate_text(args.model_path, args.tokenizer_path, args.prompt)
        print(f"Generated text: {generated_text}")
        print_metrics("Post-inference")

if __name__ == "__main__":
    main()