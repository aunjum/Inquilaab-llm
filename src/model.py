import torch
import torch.nn as nn

class SmallGPT(nn.Module):
    def __init__(self, vocab_size, embed_size=128, num_layers=2, num_heads=4, block_size=128, dropout=0.1):
        super().__init__()
        self.block_size = block_size
        self.embed_size = embed_size
        
        self.token_embedding = nn.Embedding(vocab_size, embed_size)
        self.position_embedding = nn.Embedding(block_size, embed_size)
        self.dropout = nn.Dropout(dropout)
        
        encoder_layer = nn.TransformerEncoderLayer(
            d_model=embed_size, nhead=num_heads, dropout=dropout, batch_first=True
        )
        self.layers = nn.ModuleList([encoder_layer for _ in range(num_layers)])
        self.ln_f = nn.LayerNorm(embed_size)
        self.head = nn.Linear(embed_size, vocab_size, bias=False)

    def forward(self, x):
        B, T = x.shape
        assert T <= self.block_size, "Input sequence too long"
        
        tok_emb = self.token_embedding(x)
        pos_emb = self.position_embedding(torch.arange(T, device=x.device))
        x = self.dropout(tok_emb + pos_emb)
        
        for layer in self.layers:
            x = layer(x)
        
        x = self.ln_f(x)
        logits = self.head(x)
        return logits