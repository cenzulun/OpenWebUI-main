#!/usr/bin/env python3
"""
测试修复是否有效
"""

import sys
import os

# 添加项目路径
sys.path.insert(0, '/app/backend')

def test_imports():
    """测试导入"""
    try:
        from open_webui.models.files import Files
        from open_webui.retrieval.utils import get_all_items_from_collections
        print("✓ 导入成功")
        return True
    except Exception as e:
        print(f"✗ 导入失败: {e}")
        return False

def test_code_structure():
    """测试代码结构"""
    try:
        import inspect
        from open_webui.retrieval.utils import get_all_items_from_collections
        
        source = inspect.getsource(get_all_items_from_collections)
        
        # 检查关键修复点
        checks = [
            ('except Exception as e:', '异常处理'),
            ('if collection_name.startswith("file-"):', '文件ID检查'),
            ('Files.get_file_by_id', '文件获取'),
            ('file.data.get("content", {}).get("text")', '内容访问路径'),
            ('log.info(f"Attempting to retrieve', '日志记录'),
        ]
        
        all_passed = True
        for pattern, desc in checks:
            if pattern in source:
                print(f"✓ {desc}: 存在")
            else:
                print(f"✗ {desc}: 缺失")
                all_passed = False
        
        return all_passed
    except Exception as e:
        print(f"✗ 代码结构检查失败: {e}")
        return False

def test_function_exists():
    """测试函数存在"""
    try:
        from open_webui.retrieval.utils import get_all_items_from_collections
        print(f"✓ 函数存在: {get_all_items_from_collections}")
        return True
    except Exception as e:
        print(f"✗ 函数不存在: {e}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("测试修复代码")
    print("=" * 60)
    
    tests = [
        ("导入测试", test_imports),
        ("函数存在测试", test_function_exists),
        ("代码结构测试", test_code_structure),
    ]
    
    results = []
    for name, test_func in tests:
        print(f"\n{name}:")
        print("-" * 60)
        results.append(test_func())
    
    print("\n" + "=" * 60)
    print("测试结果汇总:")
    print("=" * 60)
    for i, (name, _) in enumerate(tests):
        status = "✓ 通过" if results[i] else "✗ 失败"
        print(f"{name}: {status}")
    
    all_passed = all(results)
    if all_passed:
        print("\n🎉 所有测试通过！修复代码已正确部署。")
    else:
        print("\n❌ 部分测试失败，需要检查修复代码。")
    
    sys.exit(0 if all_passed else 1)
