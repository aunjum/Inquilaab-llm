import torch
from torch.utils.data import DataLoader
from torch.optim import AdamW
from torch.nn import CrossEntropyLoss
import os
from tqdm import tqdm
from .dataset import TextDataset
from .model import SmallGPT
from .monitor import print_metrics  # Import for metrics

def train_model(dataset_path, tokenizer_path, model_path, epochs=10, batch_size=32, lr=3e-4, device='cpu'):
    """
    Trains the model with specified device.
    """
    if device == 'gpu':
        device = 'cuda' if torch.cuda.is_available() else 'cpu'
        if device == 'cpu':
            print("Warning: GPU requested but not available. Falling back to CPU.")
    
    torch_device = torch.device(device)
    print(f"Using device: {torch_device}")
    
    print_metrics("Pre-training")
    
    dataset = TextDataset(dataset_path, tokenizer_path)
    dataloader = DataLoader(dataset, batch_size=batch_size, shuffle=True)
    val_data = dataset.get_validation_data()
    
    vocab_size = dataset.tokenizer.get_vocab_size()
    model = SmallGPT(vocab_size=vocab_size).to(torch_device)
    optimizer = AdamW(model.parameters(), lr=lr)
    loss_fn = CrossEntropyLoss()
    
    for epoch in range(epochs):
        model.train()
        total_loss = 0
        for batch_idx, (inputs, targets) in enumerate(tqdm(dataloader, desc=f"Epoch {epoch+1}")):
            inputs, targets = inputs.to(torch_device), targets.to(torch_device)
            logits = model(inputs)
            loss = loss_fn(logits.view(-1, logits.size(-1)), targets.view(-1))
            
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            
            total_loss += loss.item()
        
        avg_loss = total_loss / len(dataloader)
        print(f"Epoch {epoch+1} Average Loss: {avg_loss:.4f}")
        
        # Validation
        model.eval()
        val_loss = 0
        with torch.no_grad():
            for inputs, targets in val_data[:10]:  # Sample validation
                inputs, targets = inputs.to(torch_device), targets.to(torch_device)
                logits = model(inputs.unsqueeze(0))
                loss = loss_fn(logits.view(-1, logits.size(-1)), targets.view(-1))
                val_loss += loss.item()
        print(f"Validation Loss: {val_loss / 10:.4f}")
        
        # Print metrics after each epoch
        print_metrics(f"After Epoch {epoch+1}")
    
    os.makedirs(os.path.dirname(model_path), exist_ok=True)
    torch.save(model.state_dict(), model_path)
    print(f"Model saved to {model_path}")
    
    print_metrics("Post-training")

# Usage example
if __name__ == "__main__":
    dataset_path = "../data/cleaned_text.txt"
    tokenizer_path = "../models/bangladesh_tokenizer.json"
    model_path = "../models/small_bangladesh_llm.pth"
    train_model(dataset_path, tokenizer_path, model_path, epochs=10)