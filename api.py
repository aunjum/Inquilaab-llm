"""
FastAPI service for Inquilaab-LLM
Run: uvicorn api:app --reload --host 0.0.0.0 --port 8000
Test: http://localhost:8000/docs
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import torch
from tokenizers import Tokenizer
from src.model import SmallGPT
import os
from datetime import datetime

# Initialize FastAPI app
app = FastAPI(
    title="Inquilaab-LLM API",
    description="A Bangla Language Model focused on Bangladesh History (1971 Liberation War)",
    version="1.0.0"
)

# Add CORS middleware for Postman/browser testing
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global model and tokenizer (loaded once at startup)
model = None
tokenizer = None
device = None
MODEL_INFO = {}

# Request/Response Models
class GenerateRequest(BaseModel):
    prompt: str = Field(..., description="Input text prompt", example="Bangladesh's independence was")
    max_length: int = Field(50, description="Maximum tokens to generate", ge=1, le=500)
    temperature: float = Field(1.0, description="Sampling temperature (higher = more random)", ge=0.1, le=2.0)

class GenerateResponse(BaseModel):
    prompt: str
    generated_text: str
    full_text: str
    tokens_generated: int
    model: str
    timestamp: str

class HealthResponse(BaseModel):
    status: str
    model_loaded: bool
    model_path: str
    tokenizer_path: str
    device: str
    vocab_size: int = None

# Load model at startup
@app.on_event("startup")
async def load_model():
    global model, tokenizer, device, MODEL_INFO
    
    print("🚀 Loading Inquilaab-LLM model...")
    
    # Paths
    model_path = "models/small_bangladesh_llm.pth"
    tokenizer_path = "models/bangladesh_tokenizer.json"
    
    # Check if files exist
    if not os.path.exists(model_path):
        print(f"❌ Model not found: {model_path}")
        print("💡 Train the model first: python run.py --stage train --device cpu")
        return
    
    if not os.path.exists(tokenizer_path):
        print(f"❌ Tokenizer not found: {tokenizer_path}")
        print("💡 Train tokenizer first: python run.py --stage tokenize")
        return
    
    try:
        # Load tokenizer
        tokenizer = Tokenizer.from_file(tokenizer_path)
        vocab_size = tokenizer.get_vocab_size()
        
        # Load model
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        model = SmallGPT(vocab_size=vocab_size)
        model.load_state_dict(torch.load(model_path, map_location=device))
        model.to(device)
        model.eval()
        
        # Store info
        MODEL_INFO = {
            "model_path": model_path,
            "tokenizer_path": tokenizer_path,
            "device": str(device),
            "vocab_size": vocab_size,
            "loaded": True
        }
        
        print(f"✅ Model loaded successfully!")
        print(f"   Device: {device}")
        print(f"   Vocab size: {vocab_size}")
        
    except Exception as e:
        print(f"❌ Error loading model: {e}")
        MODEL_INFO["loaded"] = False

# API Endpoints

@app.get("/", tags=["Info"])
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Welcome to Inquilaab-LLM API",
        "version": "1.0.0",
        "description": "Bangla Language Model for Bangladesh History",
        "docs": "/docs",
        "health": "/health",
        "generate": "/generate (POST)"
    }

@app.get("/health", response_model=HealthResponse, tags=["Info"])
async def health_check():
    """Check if model is loaded and ready"""
    return HealthResponse(
        status="healthy" if MODEL_INFO.get("loaded", False) else "model_not_loaded",
        model_loaded=MODEL_INFO.get("loaded", False),
        model_path=MODEL_INFO.get("model_path", ""),
        tokenizer_path=MODEL_INFO.get("tokenizer_path", ""),
        device=MODEL_INFO.get("device", ""),
        vocab_size=MODEL_INFO.get("vocab_size")
    )

@app.post("/generate", response_model=GenerateResponse, tags=["Generation"])
async def generate_text(request: GenerateRequest):
    """
    Generate text completion from a prompt
    
    Example:
    ```json
    {
        "prompt": "Bangladesh's independence was",
        "max_length": 50,
        "temperature": 1.0
    }
    ```
    """
    # Check if model is loaded
    if model is None or tokenizer is None:
        raise HTTPException(
            status_code=503,
            detail="Model not loaded. Please train the model first: python run.py --stage train"
        )
    
    try:
        # Tokenize input
        input_ids = torch.tensor([tokenizer.encode(request.prompt).ids]).to(device)
        
        # Generate
        with torch.no_grad():
            output_ids = input_ids.clone()
            
            for _ in range(request.max_length):
                # Get predictions
                logits = model(output_ids)
                logits = logits[:, -1, :] / request.temperature
                
                # Sample next token
                probs = torch.softmax(logits, dim=-1)
                next_token = torch.multinomial(probs, 1)
                
                # Append to output
                output_ids = torch.cat([output_ids, next_token], dim=1)
        
        # Decode output
        full_text = tokenizer.decode(output_ids[0].tolist())
        generated_only = tokenizer.decode(output_ids[0, input_ids.shape[1]:].tolist())
        
        return GenerateResponse(
            prompt=request.prompt,
            generated_text=generated_only,
            full_text=full_text,
            tokens_generated=output_ids.shape[1] - input_ids.shape[1],
            model="Inquilaab-LLM-v1.0",
            timestamp=datetime.now().isoformat()
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Generation failed: {str(e)}")

@app.get("/model-info", tags=["Info"])
async def model_info():
    """Get detailed model information"""
    if not MODEL_INFO.get("loaded", False):
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    return {
        "name": "Inquilaab-LLM",
        "version": "1.0.0",
        "description": "Small Bangla language model focused on Bangladesh history (1971 Liberation War)",
        "architecture": "SmallGPT (Transformer-based)",
        "parameters": {
            "vocab_size": MODEL_INFO.get("vocab_size"),
            "embedding_dim": 128,
            "num_layers": 2,
            "num_heads": 4,
            "block_size": 128
        },
        "training": {
            "dataset": "Bangladesh History corpus",
            "tokenizer": "BPE (Byte-Pair Encoding)",
            "language": ["Bangla", "English"]
        },
        "device": MODEL_INFO.get("device"),
        "license": "MIT"
    }

# Run with: uvicorn api:app --reload --host 0.0.0.0 --port 8000
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

