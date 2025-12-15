import requests
import json

BASE_URL = "https://ai.skyq.tech/api"
API_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpZCI6ImQ5NTIzM2VhLTYxY2ItNDY1NC05MGI4LTFkNjRhZGI0ZjE0YiJ9.bBlFzDMgLkNNim-8jGBXBeIkBNYC9HBqEvPPkgjRv3Q"
MODEL = "llama3:8b"

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

def test_deep_debug():
    print(f"\n--- Deep Debugging Model: {MODEL} ---")
    url = f"{BASE_URL}/chat/completions"
    
    ocr_text = "Invoice #12345 Total: $500.00 Date: 2023-01-01"
    
    system_prompt = "You are an expert ERP consultant. Extract structured data."
    
    messages = [
        {"role": "system", "content": system_prompt},
        {
            "role": "user", 
            "content": f"Analyze this screenshot based on the extracted text. Extracted text context: {ocr_text}\n\nNote: Image analysis is disabled. Rely on the text context."
        }
    ]
    
    data = {
        "model": MODEL,
        "messages": messages,
        "temperature": 0.0
    }
    
    print("Sending payload:")
    print(json.dumps(data, indent=2))
    
    try:
        response = requests.post(url, headers=headers, json=data, timeout=30)
        print(f"\nStatus Code: {response.status_code}")
        print("Raw Response Headers:", response.headers)
        print("Raw Response Body:")
        print(response.text)
        
    except Exception as e:
        print(f"Exception: {e}")

if __name__ == "__main__":
    test_deep_debug()
