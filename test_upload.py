#!/usr/bin/env python3
import requests
import time

# 简单测试文件上传功能
def test_file_upload():
    base_url = "http://localhost:3000"
    
    # 1. 检查服务是否可用
    print("1. 检查服务状态...")
    try:
        response = requests.get(f"{base_url}/api/version")
        print(f"   服务状态: {response.status_code}")
    except Exception as e:
        print(f"   错误: {e}")
        return
    
    # 2. 检查是否有活跃聊天
    print("\n2. 获取聊天列表...")
    try:
        response = requests.get(f"{base_url}/api/v1/chats/?page=1")
        print(f"   响应: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   聊天数量: {len(data.get('items', []))}")
            if data.get('items'):
                chat_id = data['items'][0]['id']
                print(f"   使用聊天ID: {chat_id}")
                
                # 3. 检查文件列表
                print(f"\n3. 检查文件列表...")
                response = requests.get(f"{base_url}/api/v1/files/")
                print(f"   文件响应: {response.status_code}")
                if response.status_code == 200:
                    files_data = response.json()
                    print(f"   文件数量: {len(files_data.get('files', []))}")
                    
                    # 检查最近的文件
                    if files_data.get('files'):
                        latest_file = files_data['files'][0]
                        file_id = latest_file.get('id')
                        print(f"\n4. 测试文件检索...")
                        print(f"   文件ID: {file_id}")
                        
                        # 尝试获取文件内容
                        response = requests.get(f"{base_url}/api/v1/files/{file_id}/data")
                        print(f"   文件内容响应: {response.status_code}")
                        if response.status_code == 200:
                            file_data = response.json()
                            print(f"   内容长度: {len(file_data.get('content', {}).get('text', ''))}")
                            print("   ✓ 文件内容获取成功")
                        else:
                            print(f"   ✗ 获取文件内容失败: {response.text}")
    except Exception as e:
        print(f"   错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_file_upload()
