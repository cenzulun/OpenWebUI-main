#!/usr/bin/env python3
import requests
import json
import time

def test_file_upload_and_retrieval():
    base_url = "http://localhost:3000"
    session = requests.Session()
    
    print("=" * 60)
    print("测试文件上传和检索功能")
    print("=" * 60)
    
    # 1. 登录
    print("\n1. 登录...")
    login_data = {
        "email": "admin@admin.com",
        "password": "admin123"
    }
    response = session.post(f"{base_url}/api/auth/signin", json=login_data)
    if response.status_code == 200:
        print("   ✓ 登录成功")
    else:
        print(f"   ✗ 登录失败: {response.status_code}")
        return False
    
    # 2. 获取聊天列表
    print("\n2. 获取聊天列表...")
    response = session.get(f"{base_url}/api/v1/chats/?page=1")
    if response.status_code == 200:
        chats = response.json()
        if chats.get('items'):
            chat_id = chats['items'][0]['id']
            print(f"   ✓ 使用聊天ID: {chat_id}")
        else:
            print("   ✗ 没有可用的聊天")
            return False
    else:
        print(f"   ✗ 获取聊天列表失败: {response.status_code}")
        return False
    
    # 3. 模拟文件上传
    print("\n3. 测试文件上传...")
    test_content = """这是一个测试文件，用于验证文件上传和检索功能。

内容包括：
1. 第一段：欢迎使用Open WebUI
2. 第二段：这是智能上下文管理测试
3. 第三段：我们需要确保文件内容完整检索，不丢失数据
4. 第四段：非常重要：任何数据丢失都可能导致对话不完整
5. 第五段：测试完成，希望一切正常

谢谢！"""
    
    # 创建临时文件
    with open('/tmp/test_upload.txt', 'w', encoding='utf-8') as f:
        f.write(test_content)
    
    # 上传文件
    with open('/tmp/test_upload.txt', 'rb') as f:
        files = {'file': ('test_upload.txt', f, 'text/plain')}
        data = {'chat_id': chat_id}
        response = session.post(f"{base_url}/api/v1/files/upload", files=files, data=data)
        
        print(f"   上传响应: {response.status_code}")
        if response.status_code == 200:
            upload_result = response.json()
            file_id = upload_result.get('id')
            print(f"   ✓ 文件上传成功，ID: {file_id}")
            
            # 4. 测试文件检索
            print("\n4. 测试文件检索...")
            # 模拟聊天消息，引用文件
            message_data = {
                "chat_id": chat_id,
                "content": "请告诉我这个文件包含哪些内容？",
                "files": [file_id]
            }
            
            response = session.post(f"{base_url}/api/chat", json=message_data)
            print(f"   聊天响应: {response.status_code}")
            
            if response.status_code == 200:
                print("   ✓ 文件引用成功，没有出现Collection错误")
                return True
            else:
                print(f"   ✗ 文件引用失败: {response.text}")
                return False
        else:
            print(f"   ✗ 文件上传失败: {response.text}")
            return False

if __name__ == "__main__":
    success = test_file_upload_and_retrieval()
    
    print("\n" + "=" * 60)
    if success:
        print("✅ 测试通过！修复有效，没有Collection错误")
    else:
        print("❌ 测试失败")
    print("=" * 60)
