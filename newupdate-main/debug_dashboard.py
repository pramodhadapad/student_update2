import requests

BASE_URL = 'http://127.0.0.1:5000'
s = requests.Session()

# Login
print("Logging in...")
resp = s.post(f'{BASE_URL}/auth/login', data={
    'email': 'teacher@test.com',
    'password': 'password123'
})
print(f"Login Status: {resp.status_code}")

# Get Dashboard
print("Fetching Dashboard...")
resp = s.get(f'{BASE_URL}/teacher/dashboard')
print(f"Dashboard Status: {resp.status_code}")
if resp.status_code != 200:
    print("Error Content:")
    print(resp.text)
else:
    print("Dashboard Loaded Successfully (Head):")
    print(resp.text[:500])
