import base64
import requests
import os

# Config
BASE_URL = "https://ai.skyq.tech/api"
API_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpZCI6ImQ5NTIzM2VhLTYxY2ItNDY1NC05MGI4LTFkNjRhZGI0ZjE0YiJ9.bBlFzDMgLkNNim-8jGBXBeIkBNYC9HBqEvPPkgjRv3Q"
MODEL = "llava-llama3:latest"

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

def test_text_only():
    print(f"\n--- Testing Text Only ({MODEL}) ---")
    url = f"{BASE_URL}/chat/completions"
    data = {
        "model": MODEL,
        "messages": [{"role": "user", "content": "What is 2+2?"}]
    }
    try:
        response = requests.post(url, headers=headers, json=data)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print("Success:", response.json()['choices'][0]['message']['content'])
        else:
            print("Failed:", response.text)
    except Exception as e:
        print(f"Exception: {e}")

def test_vision():
    print(f"\n--- Testing Vision ({MODEL}) ---")
    # Create a small 1x1 white pixel image
    base64_image = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAAAAAA6fptVAAAACklEQVR4nGNiAAAABgDNjd8qAAAAAElFTkSuQmCC"
    
    url = f"{BASE_URL}/chat/completions"
    data = {
        "model": MODEL,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": "What color is this image?"},
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{base64_image}"
                        }
                    }
                ]
            }
        ]
    }
    try:
        response = requests.post(url, headers=headers, json=data)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print("Success:", response.json()['choices'][0]['message']['content'])
        else:
            print("Failed:", response.text)
    except Exception as e:
        print(f"Exception: {e}")

if __name__ == "__main__":
    test_text_only()
    test_vision()
