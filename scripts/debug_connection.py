import requests
import json

# Config
BASE_URL = "https://ai.skyq.tech"
API_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpZCI6ImQ5NTIzM2VhLTYxY2ItNDY1NC05MGI4LTFkNjRhZGI0ZjE0YiJ9.bBlFzDMgLkNNim-8jGBXBeIkBNYC9HBqEvPPkgjRv3Q"

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

def check_endpoint(name, method, path, data=None):
    url = f"{BASE_URL}{path}"
    print(f"\n--- Testing {name}: {url} ---")
    try:
        if method == "GET":
            response = requests.get(url, headers=headers)
        else:
            response = requests.post(url, headers=headers, json=data)
        
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            try:
                content = response.json()
                print("Success. Response snippet:")
                print(str(content)[:200])
                return True
            except:
                print("Success (No JSON). Text:", response.text[:100])
                return True
        else:
            print(f"Failed. Response: {response.text}")
            return False
    except Exception as e:
        print(f"Exception: {e}")
        return False

# 1. List Models (Standard Open WebUI)
check_endpoint("List Models (Open WebUI)", "GET", "/api/models")

# 2. List Models (Ollama Proxy)
check_endpoint("List Models (Ollama)", "GET", "/ollama/api/tags")

# 3. Test Embedding (Ollama Proxy)
check_endpoint("Embedding (Ollama Path)", "POST", "/ollama/api/embed", {
    "model": "nomic-embed-text",
    "input": "test"
})

# 4. Test Embedding (Alternative Path - sometimes /api/ollama/...)
check_endpoint("Embedding (Alt Path 1)", "POST", "/api/ollama/api/embed", {
    "model": "nomic-embed-text",
    "input": "test"
})

# 5. Test Embedding (Standard OpenAI Path)
check_endpoint("Embedding (OpenAI Path)", "POST", "/api/embeddings", {
    "model": "nomic-embed-text",
    "input": "test"
})

# 6. Test Chat Completion (Standard OpenAI Path)
check_endpoint("Chat Completion", "POST", "/api/chat/completions", {
    "model": "llama3.1:latest",
    "messages": [{"role": "user", "content": "Hello, are you there?"}],
    "stream": False
})
