import requests

GOOGLE_URL = "https://google.com"
headers = {
    "Accept": "application/json",
    "Content-Type": "application/json"
}

response = requests.get(GOOGLE_URL, headers=headers, timeout=5)
try:
    response.raise_for_status()
except requests.exceptions.HTTPError as e:
    print(f"HTTP error occurred: {e}")
    print("Response status code:", response.status_code)
    print("Response headers:", response.headers)
    print("Response content:", response.text)
    exit(1)

print("Response status code:", response.status_code)
print("Response headers:", response.headers)
print("Response content:", response.text)
print("Static check app.py executed successfully.")
