import requests
import json

# Config
BASE_URL = "https://ai.skyq.tech"
API_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpZCI6ImQ5NTIzM2VhLTYxY2ItNDY1NC05MGI4LTFkNjRhZGI0ZjE0YiJ9.bBlFzDMgLkNNim-8jGBXBeIkBNYC9HBqEvPPkgjRv3Q"

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

def check_embedding(name, path, model):
    url = f"{BASE_URL}{path}"
    print(f"\n--- Testing {name}: {url} (Model: {model}) ---")
    data = {
        "model": model,
        "input": "test"
    }
    try:
        response = requests.post(url, headers=headers, json=data)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print("Success!")
            return True
        else:
            print(f"Failed. Response: {response.text[:200]}")
            return False
    except Exception as e:
        print(f"Exception: {e}")
        return False

# 1. Test /ollama/api/embed with llama3:8b (Known to exist)
check_embedding("Ollama Embed (llama3:8b)", "/ollama/api/embed", "llama3:8b")

# 2. Test /ollama/api/embed with nomic-embed-text (Suspected missing)
check_embedding("Ollama Embed (nomic)", "/ollama/api/embed", "nomic-embed-text")

# 3. Test /v1/embeddings (OpenAI Standard)
check_embedding("OpenAI v1 Embed", "/v1/embeddings", "nomic-embed-text")

# 4. Test /api/v1/embeddings
check_embedding("OpenAI /api/v1 Embed", "/api/v1/embeddings", "nomic-embed-text")

# 5. Test Chat with llama3:8b (Sanity check)
print("\n--- Testing Chat (llama3:8b) ---")
url = f"{BASE_URL}/api/chat/completions"
data = {
    "model": "llama3:8b",
    "messages": [{"role": "user", "content": "hi"}]
}
try:
    response = requests.post(url, headers=headers, json=data)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        print("Chat Success")
    else:
        print(f"Chat Failed: {response.text[:200]}")
except Exception as e:
    print(f"Chat Exception: {e}")
