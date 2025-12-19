#!/usr/bin/env python3
import requests
import json
import time

def test_complete_flow():
    base_url = "http://localhost:3000"
    session = requests.Session()
    
    print("=" * 60)
    print("Complete File Upload and Retrieval Test")
    print("=" * 60)
    
    # 1. Login
    print("\n1. Login...")
    login_data = {
        "email": "admin@admin.com",
        "password": "admin123"
    }
    response = session.post(f"{base_url}/api/auth/signin", json=login_data)
    print(f"   Login response: {response.status_code}")
    if response.status_code != 200:
        print(f"   Login failed: {response.text}")
        return False
    
    # 2. Get chat list
    print("\n2. Get chat list...")
    response = session.get(f"{base_url}/api/v1/chats/?page=1")
    print(f"   Chat list response: {response.status_code}")
    if response.status_code != 200:
        print(f"   Failed to get chats: {response.text}")
        return False
    
    chats = response.json()
    if not chats.get('items'):
        print("   No chats available")
        return False
    
    chat_id = chats['items'][0]['id']
    print(f"   Using chat ID: {chat_id}")
    
    # 3. Upload file
    print("\n3. Upload file...")
    test_content = """Name,Age,Department,Salary,Join Date
张三,28,技术部,15000,2023-01-15
李四,32,产品部,18000,2022-03-20
王五,26,市场部,12000,2024-02-10
赵六,35,财务部,20000,2021-07-01
钱七,29,人事部,13000,2023-05-25
孙八,31,技术部,16000,2022-11-30
周九,27,产品部,14000,2024-01-08
吴十,33,市场部,17000,2021-09-12"""
    
    with open('/tmp/test_upload.csv', 'w', encoding='utf-8') as f:
        f.write(test_content)
    
    with open('/tmp/test_upload.csv', 'rb') as f:
        files = {'file': ('test_upload.csv', f, 'text/csv')}
        data = {'chat_id': chat_id}
        response = session.post(f"{base_url}/api/v1/files/upload", files=files, data=data)
        
        print(f"   Upload response: {response.status_code}")
        if response.status_code != 200:
            print(f"   Upload failed: {response.text}")
            return False
        
        upload_result = response.json()
        file_id = upload_result.get('id')
        print(f"   ✓ File uploaded successfully, ID: {file_id}")
        
        # 4. Verify file content in database
        print("\n4. Verify file content...")
        time.sleep(2)  # Wait for processing
        
        # Get file details
        response = session.get(f"{base_url}/api/v1/files/{file_id}/data")
        print(f"   File data response: {response.status_code}")
        if response.status_code == 200:
            file_data = response.json()
            content_text = file_data.get('content', {}).get('text', '')
            print(f"   Content length: {len(content_text)}")
            if content_text:
                print(f"   Content preview: {content_text[:100]}")
                print(f"   ✓ File content is preserved!")
            else:
                print(f"   ✗ File content is empty")
                return False
        else:
            print(f"   Failed to get file data: {response.text}")
            return False
        
        # 5. Test retrieval in chat
        print("\n5. Test retrieval in chat...")
        message_data = {
            "chat_id": chat_id,
            "content": "请告诉我这个文件包含哪些数据？",
            "files": [file_id]
        }
        
        response = session.post(f"{base_url}/api/chat", json=message_data)
        print(f"   Chat response: {response.status_code}")
        
        if response.status_code == 200:
            print(f"   ✓ File retrieval successful!")
            return True
        else:
            print(f"   ✗ File retrieval failed: {response.text}")
            return False

if __name__ == "__main__":
    success = test_complete_flow()
    
    print("\n" + "=" * 60)
    if success:
        print("SUCCESS: All tests passed! Fix is working correctly.")
    else:
        print("FAIL: Some tests failed")
    print("=" * 60)
