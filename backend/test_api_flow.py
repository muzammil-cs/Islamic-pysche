import requests
import json
import sys

BASE_URL = "http://localhost:8001"

def run_test():
    print("----------------------------------------------------------------")
    print("Testing Authentication and Chat Flow")
    print("----------------------------------------------------------------")
    
    email = "test_user_api@example.com"
    password = "Str0ngP@ssw0rd!2024"
    
    # 1. Register
    print(f"\n[1] Registering user: {email}")
    reg_url = f"{BASE_URL}/api/auth/registration/"
    payload = {
        "email": email,
        "password1": password,
        "password2": password
    }
    
    try:
        r = requests.post(reg_url, json=payload)
        print(f"Status: {r.status_code}")
        if r.status_code == 201:
            print("Registration Successful")
            token = r.json().get("access_token") or r.json().get("key")
        elif r.status_code == 400 and "already exists" in r.text:
             print("User already exists, proceeding to login.")
        else:
            print(f"Registration Failed: {r.text[:500]}")
            # Try login anyway
    except Exception as e:
        print(f"Connection Failed: {e}")
        return

    # 2. Login
    print(f"\n[2] Logging in")
    login_url = f"{BASE_URL}/api/auth/login/"
    login_payload = {
        "email": email,
        "password": password
    }
    
    session = requests.Session()
    token = None
    
    r = requests.post(login_url, json=login_payload)
    print(f"Status: {r.status_code}")
    
    if r.status_code == 200:
        data = r.json()
        token = data.get("access") or data.get("key")
        print(f"Login Successful. Token: {token[:20]}...")
    else:
        print(f"Login Failed: {r.text[:500]}")
        return

    if not token:
        print("No token received.")
        return

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    # 3. Create Conversation
    print(f"\n[3] Creating Conversation")
    conv_url = f"{BASE_URL}/api/chat/conversations/"
    r = requests.post(conv_url, headers=headers)
    print(f"Status: {r.status_code}")
    
    conv_id = None
    if r.status_code == 201:
        conv_data = r.json()
        conv_id = conv_data.get("id")
        print(f"Conversation Created. ID: {conv_id}")
    else:
        print(f"Create Conversation Failed: {r.text[:500]}")
        return

    # 4. Send Message
    print(f"\n[4] Sending Message (RAG + LLM)")
    msg_url = f"{BASE_URL}/api/chat/conversations/{conv_id}/add_message/"
    msg_payload = {
        "content": "I am feeling very anxious about my final exams. What advice can you give me?"
    }
    
    print(f"Sending query: {msg_payload['content']}")
    r = requests.post(msg_url, json=msg_payload, headers=headers)
    print(f"Status: {r.status_code}")
    
    if r.status_code == 200:
        msg_data = r.json()
        print("\n--- Response ---")
        print(f"Role: {msg_data.get('role')}")
        print(f"Content: {msg_data.get('content')}")
        print("--- Sources ---")
        sources = msg_data.get('sources', [])
        for s in sources:
            print(f"- {s.get('reference')} ({s.get('domain')})")
    else:
        print(f"Send Message Failed: {r.text[:500]}")

if __name__ == "__main__":
    run_test()
