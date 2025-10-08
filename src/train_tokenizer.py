from tokenizers import Tokenizer
from tokenizers.models import BPE
from tokenizers.trainers import BpeTrainer
from tokenizers.pre_tokenizers import Whitespace

def train_tokenizer(input_file, output_path, vocab_size=30000):
    """
    Trains a BPE tokenizer on the cleaned text.
    """
    tokenizer = Tokenizer(BPE(unk_token="[UNK]"))
    tokenizer.pre_tokenizer = Whitespace()
    
    trainer = BpeTrainer(
        special_tokens=["[UNK]", "[CLS]", "[SEP]", "[PAD]", "[MASK]"],
        vocab_size=vocab_size
    )
    
    files = [input_file]
    tokenizer.train(files, trainer)
    tokenizer.save(output_path)
    print(f"Tokenizer trained and saved to {output_path}")

# Usage example
if __name__ == "__main__":
    input_file = "../data/cleaned_text.txt"
    output_path = "../models/bangladesh_tokenizer.json"
    train_tokenizer(input_file, output_path)