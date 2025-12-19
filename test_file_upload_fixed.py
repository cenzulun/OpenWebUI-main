#!/usr/bin/env python3
import requests
import json
import time

def test_file_upload_and_retrieval():
    base_url = "http://localhost:3000"
    session = requests.Session()
    
    print("=" * 60)
    print("Testing File Upload and Retrieval")
    print("=" * 60)
    
    # 1. Login
    print("\n1. Login...")
    login_data = {
        "email": "admin@admin.com",
        "password": "admin123"
    }
    response = session.post(f"{base_url}/api/auth/signin", json=login_data)
    if response.status_code == 200:
        print("   [OK] Login successful")
    else:
        print(f"   [FAIL] Login failed: {response.status_code}")
        return False
    
    # 2. Get chat list
    print("\n2. Get chat list...")
    response = session.get(f"{base_url}/api/v1/chats/?page=1")
    if response.status_code == 200:
        chats = response.json()
        if chats.get('items'):
            chat_id = chats['items'][0]['id']
            print(f"   [OK] Using chat ID: {chat_id}")
        else:
            print("   [FAIL] No chats available")
            return False
    else:
        print(f"   [FAIL] Get chat list failed: {response.status_code}")
        return False
    
    # 3. Test file upload
    print("\n3. Testing file upload...")
    test_content = """This is a test file for verifying file upload and retrieval functionality.

Content includes:
1. First paragraph: Welcome to Open WebUI
2. Second paragraph: This is smart context management test
3. Third paragraph: We need to ensure complete file content retrieval without data loss
4. Fourth paragraph: Very important: any data loss may cause incomplete conversations
5. Fifth paragraph: Test complete, hope everything works fine

Thank you!"""
    
    # Create temp file
    with open('/tmp/test_upload.txt', 'w', encoding='utf-8') as f:
        f.write(test_content)
    
    # Upload file
    with open('/tmp/test_upload.txt', 'rb') as f:
        files = {'file': ('test_upload.txt', f, 'text/plain')}
        data = {'chat_id': chat_id}
        response = session.post(f"{base_url}/api/v1/files/upload", files=files, data=data)
        
        print(f"   Upload response: {response.status_code}")
        if response.status_code == 200:
            upload_result = response.json()
            file_id = upload_result.get('id')
            print(f"   [OK] File uploaded successfully, ID: {file_id}")
            
            # 4. Test file retrieval
            print("\n4. Testing file retrieval...")
            # Simulate chat message referencing file
            message_data = {
                "chat_id": chat_id,
                "content": "Please tell me what this file contains?",
                "files": [file_id]
            }
            
            response = session.post(f"{base_url}/api/chat", json=message_data)
            print(f"   Chat response: {response.status_code}")
            
            if response.status_code == 200:
                print("   [OK] File reference successful, no Collection error")
                return True
            else:
                print(f"   [FAIL] File reference failed: {response.text}")
                return False
        else:
            print(f"   [FAIL] File upload failed: {response.text}")
            return False

if __name__ == "__main__":
    success = test_file_upload_and_retrieval()
    
    print("\n" + "=" * 60)
    if success:
        print("SUCCESS: Test passed! Fix is effective, no Collection error")
    else:
        print("FAIL: Test failed")
    print("=" * 60)
