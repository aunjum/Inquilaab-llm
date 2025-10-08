import torch
from tokenizers import Tokenizer
from .model import SmallGPT

def generate_text(model_path, tokenizer_path, prompt, max_length=50, temperature=1.0):
    """
    Generates text based on a prompt.
    """
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    tokenizer = Tokenizer.from_file(tokenizer_path)
    vocab_size = tokenizer.get_vocab_size()
    
    model = SmallGPT(vocab_size=vocab_size)
    model.load_state_dict(torch.load(model_path, map_location=device))
    model.to(device)
    model.eval()
    
    input_ids = torch.tensor([tokenizer.encode(prompt).ids]).to(device)
    
    with torch.no_grad():
        for _ in range(max_length):
            logits = model(input_ids)
            logits = logits[:, -1, :] / temperature
            next_token = torch.multinomial(torch.softmax(logits, dim=-1), 1)
            input_ids = torch.cat([input_ids, next_token], dim=1)
    
    generated = tokenizer.decode(input_ids[0].tolist())
    return generated

# Usage example
if __name__ == "__main__":
    model_path = "../models/small_bangladesh_llm.pth"
    tokenizer_path = "../models/bangladesh_tokenizer.json"
    prompt = "The history of Bangladesh"
    print(generate_text(model_path, tokenizer_path, prompt))