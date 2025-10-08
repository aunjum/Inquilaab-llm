# 🚀 Inquilaab-LLM API Guide

## Quick Start

### 1. Install Dependencies
```bash
# Activate venv
venv\Scripts\activate

# Install FastAPI and uvicorn
pip install fastapi uvicorn pydantic
# Or: pip install -r requirements.txt
```

### 2. Start the API Server
```bash
# Start the server
python api.py

# Or use uvicorn directly:
uvicorn api:app --reload --host 0.0.0.0 --port 8000
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
🚀 Loading Inquilaab-LLM model...
✅ Model loaded successfully!
```

### 3. Access API Documentation
Open in browser:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---

## 📮 Testing with Postman

### Endpoint 1: Health Check (GET)
**URL**: `http://localhost:8000/health`  
**Method**: GET

**Response**:
```json
{
  "status": "healthy",
  "model_loaded": true,
  "model_path": "models/small_bangladesh_llm.pth",
  "tokenizer_path": "models/bangladesh_tokenizer.json",
  "device": "cpu",
  "vocab_size": 30000
}
```

---

### Endpoint 2: Generate Text (POST) ⭐

**URL**: `http://localhost:8000/generate`  
**Method**: POST  
**Headers**:
```
Content-Type: application/json
```

**Body** (raw JSON):
```json
{
  "prompt": "Bangladesh's independence was",
  "max_length": 50,
  "temperature": 1.0
}
```

**Response**:
```json
{
  "prompt": "Bangladesh's independence was",
  "generated_text": " achieved in 1971 after a nine-month liberation war...",
  "full_text": "Bangladesh's independence was achieved in 1971...",
  "tokens_generated": 50,
  "model": "Inquilaab-LLM-v1.0",
  "timestamp": "2024-12-20T15:30:45.123456"
}
```

**Parameters**:
- `prompt` (required): Your input text
- `max_length` (optional): Number of tokens to generate (default: 50, max: 500)
- `temperature` (optional): Creativity (0.1-2.0, default: 1.0)
  - Lower (0.5) = More focused/deterministic
  - Higher (1.5) = More creative/random

---

### Endpoint 3: Model Info (GET)

**URL**: `http://localhost:8000/model-info`  
**Method**: GET

**Response**:
```json
{
  "name": "Inquilaab-LLM",
  "version": "1.0.0",
  "description": "Small Bangla language model focused on Bangladesh history",
  "architecture": "SmallGPT (Transformer-based)",
  "parameters": {
    "vocab_size": 30000,
    "embedding_dim": 128,
    "num_layers": 2,
    "num_heads": 4,
    "block_size": 128
  },
  "device": "cpu",
  "license": "MIT"
}
```

---

## 📝 Postman Collection Examples

### Example 1: Simple Prompt
```json
{
  "prompt": "বাংলাদেশের স্বাধীনতা"
}
```

### Example 2: History Question
```json
{
  "prompt": "১৯৭১ সালের মুক্তিযুদ্ধ",
  "max_length": 100,
  "temperature": 0.8
}
```

### Example 3: English Prompt
```json
{
  "prompt": "Bangladesh Liberation War of 1971",
  "max_length": 75,
  "temperature": 1.2
}
```

---

## 🧪 Testing Tips

### 1. Test Health First
Always check `/health` endpoint to ensure model is loaded.

### 2. Adjust Temperature
- **0.5-0.7**: More factual, repetitive
- **0.8-1.0**: Balanced (recommended)
- **1.2-1.5**: More creative, diverse
- **1.6-2.0**: Very random, experimental

### 3. Token Length
- Short (20-50): Quick responses
- Medium (50-100): Paragraph
- Long (100-200): Extended text

### 4. Handle Errors
```json
// Model not loaded
{
  "detail": "Model not loaded. Please train the model first"
}

// Invalid input
{
  "detail": "Generation failed: [error message]"
}
```

---

## 🌐 CORS Support

The API has CORS enabled, so you can test from:
- ✅ Postman
- ✅ Browser console
- ✅ Frontend apps
- ✅ cURL

---

## 🔧 Advanced Usage

### Using cURL
```bash
# Health check
curl http://localhost:8000/health

# Generate text
curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Bangladesh independence", "max_length": 50}'
```

### Using Python
```python
import requests

response = requests.post(
    "http://localhost:8000/generate",
    json={
        "prompt": "বাংলাদেশের ইতিহাস",
        "max_length": 100,
        "temperature": 1.0
    }
)

print(response.json()["generated_text"])
```

### Using JavaScript
```javascript
fetch('http://localhost:8000/generate', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({
    prompt: "Bangladesh's independence",
    max_length: 50,
    temperature: 1.0
  })
})
.then(res => res.json())
.then(data => console.log(data.generated_text));
```

---

## 🐛 Troubleshooting

### Error: "Model not loaded"
```bash
# Train model first
python run.py --stage all --device cpu --epochs 10
```

### Error: "Connection refused"
```bash
# Make sure server is running
python api.py
```

### Error: "Address already in use"
```bash
# Change port
uvicorn api:app --port 8001
```

---

## 📊 Performance

- **Startup time**: ~5-10 seconds (model loading)
- **Response time**: 1-3 seconds (depends on max_length)
- **Concurrent requests**: Supported
- **Memory usage**: ~500MB-1GB

---

## 🚀 Deployment

### Local Development
```bash
uvicorn api:app --reload --host 127.0.0.1 --port 8000
```

### Production
```bash
uvicorn api:app --host 0.0.0.0 --port 8000 --workers 4
```

### Docker (Future)
```dockerfile
FROM python:3.10
COPY . /app
WORKDIR /app
RUN pip install -r requirements.txt
CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]
```

---

Enjoy testing! 🎉


