#!/usr/bin/env python3
"""
组件测试脚本
用于测试各个模块的基本功能
"""

import sys
import os

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_user_generator():
    """测试用户数据生成器"""
    print("=" * 50)
    print("测试用户数据生成器")
    print("=" * 50)
    
    try:
        from user_generator import UserDataGenerator
        
        generator = UserDataGenerator()
        
        # 生成单个用户测试
        print("生成单个用户数据:")
        user = generator.generate_user_data()
        for key, value in user.items():
            print(f"  {key}: {value}")
        
        print("\n生成批量用户数据:")
        users = generator.generate_batch_users(3)
        for i, user in enumerate(users, 1):
            print(f"  用户{i}: {user['username']} - {user['email']}")
        
        print("✅ 用户数据生成器测试通过")
        return True
        
    except Exception as e:
        print(f"❌ 用户数据生成器测试失败: {e}")
        return False

def test_account_exporter():
    """测试账号导出器"""
    print("\n" + "=" * 50)
    print("测试账号导出器")
    print("=" * 50)
    
    try:
        from account_exporter import AccountExporter
        
        exporter = AccountExporter(output_dir="test_output")
        
        # 创建测试数据
        successful_accounts = [
            {
                'username': 'testuser1',
                'email': 'test1@example.com', 
                'password': 'TestPass123!',
                'confirmPassword': 'TestPass123!'
            },
            {
                'username': 'testuser2',
                'email': 'test2@example.com',
                'password': 'TestPass456!', 
                'confirmPassword': 'TestPass456!'
            }
        ]
        
        failed_accounts = [
            {
                'username': 'failuser1',
                'email': 'fail@example.com',
                'password': 'FailPass123!',
                'failure_reason': '测试失败原因'
            }
        ]
        
        # 测试各种导出格式
        print("测试JSON导出...")
        json_file = exporter.export_to_json(successful_accounts, failed_accounts, "test_accounts.json")
        print(f"✅ JSON文件已创建: {json_file}")
        
        print("测试CSV导出...")
        csv_file = exporter.export_to_csv(successful_accounts, "test_accounts.csv")
        print(f"✅ CSV文件已创建: {csv_file}")
        
        print("测试凭据导出...")
        txt_file = exporter.export_credentials_only(successful_accounts, 'txt', "test_credentials.txt")
        print(f"✅ TXT凭据文件已创建: {txt_file}")
        
        # 测试摘要打印
        print("\n测试摘要打印:")
        exporter.print_summary(successful_accounts, failed_accounts)
        
        print("\n✅ 账号导出器测试通过")
        return True
        
    except Exception as e:
        print(f"❌ 账号导出器测试失败: {e}")
        return False

def test_config():
    """测试配置文件"""
    print("\n" + "=" * 50)
    print("测试配置文件")
    print("=" * 50)
    
    try:
        import config
        
        print("网站配置:")
        for key, value in config.WEBSITE_CONFIG.items():
            print(f"  {key}: {value}")
        
        print("\n表单选择器配置:")
        for field, selectors in config.FORM_SELECTORS.items():
            print(f"  {field}: {len(selectors)} 个选择器")
        
        print("\n爬虫配置:")
        for key, value in config.SCRAPING_CONFIG.items():
            print(f"  {key}: {value}")
        
        print("✅ 配置文件测试通过")
        return True
        
    except Exception as e:
        print(f"❌ 配置文件测试失败: {e}")
        return False

def test_selenium_basic():
    """测试Selenium基础功能"""
    print("\n" + "=" * 50)
    print("测试Selenium基础功能")
    print("=" * 50)
    
    try:
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
        
        options = Options()
        options.add_argument('--headless')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-gpu')
        
        print("正在启动Chrome浏览器...")
        driver = webdriver.Chrome(options=options)
        
        print("正在访问测试页面...")
        driver.get("https://www.google.com")
        
        print(f"页面标题: {driver.title}")
        
        driver.quit()
        print("✅ Selenium基础功能测试通过")
        return True
        
    except Exception as e:
        print(f"❌ Selenium测试失败: {e}")
        print("请确保已安装Chrome浏览器和ChromeDriver")
        return False

def main():
    """运行所有测试"""
    print("开始运行组件测试...\n")
    
    tests = [
        ("用户数据生成器", test_user_generator),
        ("账号导出器", test_account_exporter),
        ("配置文件", test_config),
        ("Selenium基础功能", test_selenium_basic)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name}测试出现异常: {e}")
            results.append((test_name, False))
    
    # 输出测试总结
    print("\n" + "=" * 60)
    print("测试结果总结")
    print("=" * 60)
    
    passed = 0
    failed = 0
    
    for test_name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
        else:
            failed += 1
    
    print(f"\n总计: {len(results)} 项测试")
    print(f"通过: {passed} 项")
    print(f"失败: {failed} 项")
    
    if failed == 0:
        print("\n🎉 所有测试都已通过，环境配置正确！")
        print("现在可以运行主程序：python run_registration.py")
    else:
        print(f"\n⚠️  有 {failed} 项测试失败，请检查环境配置")
        print("建议运行：pip install -r requirements.txt")
    
    return failed == 0

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)