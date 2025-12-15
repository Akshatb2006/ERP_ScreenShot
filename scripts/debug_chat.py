import requests
import json

BASE_URL = "https://ai.skyq.tech/api"
API_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpZCI6ImQ5NTIzM2VhLTYxY2ItNDY1NC05MGI4LTFkNjRhZGI0ZjE0YiJ9.bBlFzDMgLkNNim-8jGBXBeIkBNYC9HBqEvPPkgjRv3Q"

MODELS = ["llama3:8b", "llama3.2:3b", "deepseek-r1:8b", "gpt-oss:20b", "llava-llama3:latest"]

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

def test_model(model_name):
    print(f"\n--- Testing Model: {model_name} ---")
    url = f"{BASE_URL}/chat/completions"
    
    ocr_text = "Sample extracted text from invoice #12345 total $500.00"
    messages = [
        {"role": "system", "content": "You are an expert ERP consultant."},
        {
            "role": "user", 
            "content": f"Analyze this screenshot based on the extracted text. Extracted text context: {ocr_text}\n\nNote: Image analysis is disabled. Rely on the text context."
        }
    ]
    
    data = {
        "model": model_name,
        "messages": messages,
        "temperature": 0.1
    }
    
    try:
        response = requests.post(url, headers=headers, json=data, timeout=30)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print("Success!")
            print("Response:", response.json()['choices'][0]['message']['content'][:100] + "...")
            return True
        else:
            print(f"Failed. Response: {response.text}")
            return False
    except Exception as e:
        print(f"Exception: {e}")
        return False

if __name__ == "__main__":
    print("Starting Model Tests...")
    for model in MODELS:
        if test_model(model):
            print(f"Found working model: {model}")
            break
