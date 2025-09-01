#!/usr/bin/env python3
"""
演示脚本 - 展示如何使用各个组件
"""

import sys
import os

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from user_generator import UserDataGenerator
from account_exporter import AccountExporter

def demo_user_generation():
    """演示用户数据生成"""
    print("=" * 50)
    print("用户数据生成演示")
    print("=" * 50)
    
    generator = UserDataGenerator()
    
    # 生成5个示例用户
    users = generator.generate_batch_users(5)
    
    print(f"已生成 {len(users)} 个用户账号数据:")
    print()
    
    for i, user in enumerate(users, 1):
        print(f"用户 {i}:")
        print(f"  用户名: {user['username']}")
        print(f"  邮箱: {user['email']}")
        print(f"  密码: {user['password']}")
        print(f"  确认密码: {user['confirmPassword']}")
        print()
    
    return users

def demo_file_export(users):
    """演示文件导出"""
    print("=" * 50)
    print("文件导出演示")
    print("=" * 50)
    
    exporter = AccountExporter(output_dir="demo_output")
    
    # 模拟一些成功和失败的账号
    successful_accounts = users[:3]  # 前3个作为成功
    failed_accounts = [
        {
            **users[3],
            'failure_reason': '用户名已存在'
        },
        {
            **users[4], 
            'failure_reason': '邮箱已被使用'
        }
    ]
    
    print("模拟注册结果:")
    print(f"  成功: {len(successful_accounts)} 个账号")
    print(f"  失败: {len(failed_accounts)} 个账号")
    print()
    
    # 导出所有格式
    files_created = exporter.export_all_formats(successful_accounts, failed_accounts)
    
    print("创建的文件:")
    for format_name, filepath in files_created.items():
        print(f"  {format_name}: {filepath}")
    
    print("\n" + "-" * 30)
    print("注册结果摘要:")
    exporter.print_summary(successful_accounts, failed_accounts)
    
    return files_created

def main():
    """主演示函数"""
    print("🎯 NovelUpdates 批量注册工具演示")
    print("=" * 60)
    print()
    
    # 演示用户数据生成
    users = demo_user_generation()
    
    print("\n")
    
    # 演示文件导出
    files_created = demo_file_export(users)
    
    print("\n" + "=" * 60)
    print("演示完成!")
    print("=" * 60)
    print()
    print("📁 生成的演示文件位于: demo_output/ 目录")
    print("🚀 要开始实际注册，请运行:")
    print("   python3 run_registration.py --count 5 --no-headless")
    print()
    print("💡 小提示:")
    print("   - 首次使用建议用少量账号测试")
    print("   - 使用 --no-headless 可以看到浏览器操作过程")
    print("   - 根据网站响应调整 --delay 和 --workers 参数")

if __name__ == "__main__":
    main()