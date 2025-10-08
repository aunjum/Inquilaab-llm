import torch
from torch.utils.data import Dataset
from tokenizers import Tokenizer

class TextDataset(Dataset):
    def __init__(self, file_path, tokenizer_path, block_size=128, split_ratio=0.9):
        """
        Loads and prepares dataset. Splits into train/val (90/10).
        """
        self.tokenizer = Tokenizer.from_file(tokenizer_path)
        with open(file_path, 'r', encoding='utf-8') as f:
            text = f.read()
        self.tokens = self.tokenizer.encode(text).ids
        self.block_size = block_size
        
        # Split into train/val
        split_idx = int(len(self.tokens) * split_ratio)
        self.train_tokens = self.tokens[:split_idx]
        self.val_tokens = self.tokens[split_idx:]
        
        print(f"Train tokens: {len(self.train_tokens)}, Val tokens: {len(self.val_tokens)}")

    def __len__(self):
        return len(self.train_tokens) - self.block_size  # For training

    def __getitem__(self, idx):
        chunk = self.train_tokens[idx:idx + self.block_size + 1]
        return torch.tensor(chunk[:-1]), torch.tensor(chunk[1:])  # Input and target

    def get_validation_data(self, num_samples=1000):
        """Get a sample for validation."""
        val_dataset = []
        for i in range(min(num_samples, len(self.val_tokens) - self.block_size)):
            chunk = self.val_tokens[i:i + self.block_size + 1]
            val_dataset.append((torch.tensor(chunk[:-1]), torch.tensor(chunk[1:])))
        return val_dataset