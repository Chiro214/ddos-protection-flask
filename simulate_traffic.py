import requests
import random
import time

API_URL = "http://127.0.0.1:5000/api/ingest"
API_KEY = "super-secret-ingestion-key-123"

IPS = ["192.168.1.10", "192.168.1.25", "10.0.0.42", "172.16.0.5"]
PATHS = ["/", "/login", "/profile", "/api/data", "/assets/logo.png"]

print("Starting Mock Log Ingestion Stream...")

while True:
    logs = []
    for _ in range(random.randint(5, 15)):
        logs.append({
            "source_ip": random.choice(IPS),
            "target_url": random.choice(PATHS) + f"?t={int(time.time())}",
            "http_method": random.choice(["GET", "POST", "PUT"]),
            "status_code": random.choice([200, 201, 404, 500]),
            "user_agent": "Mozilla/5.0 (Mock Bot/1.0)"
        })
    
    try:
        response = requests.post(
            API_URL, 
            json=logs, 
            headers={"X-API-KEY": API_KEY}
        )
        if response.status_code != 200:
            print(f"Error: {response.text}")
        else:
            print(f"Sent {len(logs)} logs - Status: {response.status_code}")
    except Exception as e:
        print(f"Connection Error: {e}")
    
    time.sleep(2)
