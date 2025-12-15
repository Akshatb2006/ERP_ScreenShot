import requests
import json
import os

# Configuration
BASE_URL = "https://ai.skyq.tech"
API_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpZCI6ImQ5NTIzM2VhLTYxY2ItNDY1NC05MGI4LTFkNjRhZGI0ZjE0YiJ9.bBlFzDMgLkNNim-8jGBXBeIkBNYC9HBqEvPPkgjRv3Q"
MODEL = "llava-llama3:latest"
EMBED_MODEL = "nomic-embed-text"

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

def test_chat_api():
    print("--- Testing /api/chat/completions ---")
    url = f"{BASE_URL}/api/chat/completions"
    data = {
        "model": MODEL,
        "messages": [{"role": "user", "content": "Hello, are you working?"}]
    }
    try:
        response = requests.post(url, headers=headers, json=data)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print("Success:", response.json()['choices'][0]['message']['content'][:50] + "...")
        else:
            print("Error:", response.text)
    except Exception as e:
        print(f"Exception: {e}")

def test_ollama_embed():
    print("\n--- Testing /ollama/api/embed ---")
    url = f"{BASE_URL}/ollama/api/embed"
    data = {
        "model": EMBED_MODEL,
        "input": "Test embedding"
    }
    try:
        response = requests.post(url, headers=headers, json=data)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print("Success: Got embedding vector")
        else:
            print("Error:", response.text)
    except Exception as e:
        print(f"Exception: {e}")

def test_openai_embed():
    print("\n--- Testing /api/embeddings (Standard OpenAI) ---")
    url = f"{BASE_URL}/api/embeddings"
    data = {
        "model": EMBED_MODEL,
        "input": "Test embedding"
    }
    try:
        response = requests.post(url, headers=headers, json=data)
        print(f"Status: {response.status_code}")
        if response.status_code != 200:
             print("Error:", response.text)
        else:
             print("Success")
    except Exception as e:
        print(f"Exception: {e}")

if __name__ == "__main__":
    test_chat_api()
    test_ollama_embed()
    test_openai_embed()
