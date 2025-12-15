import sys
import os
import requests

def check_health():
    try:
        response = requests.get("http://localhost:8000/health")
        if response.status_code == 200:
            print("Health check passed!")
            return True
        else:
            print(f"Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"Health check failed: {e}")
        return False

if __name__ == "__main__":
    check_health()
