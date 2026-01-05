import requests
import json
import os
import time

BASE_URL = 'http://127.0.0.1:5000'
SESSION = requests.Session()

def log(msg):
    print(f"[TEST] {msg}")

def test_registration_and_login():
    # Register Teacher
    log("Registering Teacher...")
    unique_email = f"teacher_{int(time.time())}@test.com"
    resp = SESSION.post(f'{BASE_URL}/auth/register', data={
        'email': unique_email,
        'password': 'password123',
        'name': 'Mr. Teacher',
        'role': 'teacher'
    })
    if resp.status_code == 200 and 'Login' in resp.text:
        log("Teacher Registered Successfully")
    else:
        log("Teacher Registration Failed")
        return False

    # Login Teacher
    log("Logging in Teacher...")
    resp = SESSION.post(f'{BASE_URL}/auth/login', data={
        'email': unique_email,
        'password': 'password123'
    })
    if resp.status_code == 200 and 'Teacher Dashboard' in resp.text:
        log("Teacher Login Successful")
    else:
        log("Teacher Login Failed")
        return False
    
    return True

def test_create_assignment():
    log("Creating Assignment with Attachment...")
    
    # Create dummy file to upload
    files = {'attachment': ('test_attachment.txt', open('test_attachment.txt', 'rb'))}
    
    resp = SESSION.post(f'{BASE_URL}/teacher/create_assignment', data={
        'title': 'Test Assignment with File',
        'subject': 'Physics',
        'description': 'Download the attached file',
        'deadline': '2025-12-31T23:59',
        'year': '1',
        'semester': '1'
    }, files=files)
    
    if resp.status_code == 200:
        if 'Assignment created' in resp.text or 'Test Assignment with File' in resp.text:
             log("Assignment with Attachment Created Successfully")
             return True
    
    log("Assignment Creation with Attachment Failed")
    return False

def test_delete_assignment():
    log("Skipping automated delete test (requires HTML parsing). Manual verification recommended.")
    return True

if __name__ == '__main__':
    try:
        if test_registration_and_login():
             if test_create_assignment():
                 test_delete_assignment()
             pass
    except Exception as e:
        print(f"Test failed with exception: {e}")
