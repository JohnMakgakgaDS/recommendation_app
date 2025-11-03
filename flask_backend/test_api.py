import requests

url = "http://127.0.0.1:5000/recommend"

# Example user_id to test
user_id = 1

response = requests.post(url, json={"user_id": user_id})

# Always check status code
if response.status_code == 200:
    result = response.json()
    # ✅ Access recommendations safely
    print(f"Recommendations for user {result.get('user_id', user_id)}:")
    for movie in result.get('recommendations', []):
        print("-", movie)
else:
    print(f"Error: {response.status_code}, {response.text}")
