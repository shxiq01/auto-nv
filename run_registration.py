#!/usr/bin/env python3
"""
批量注册账号主程序
使用方法: python run_registration.py --count 100 --workers 3
"""

import argparse
import sys
import os
import logging
from datetime import datetime
import signal

# 确保可以导入本地模块
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from batch_register import BatchRegistrationBot
from config import *

def setup_logging():
    """设置日志配置"""
    log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    
    # 创建logs目录
    log_dir = 'logs'
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    # 生成日志文件名
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = os.path.join(log_dir, f"registration_{timestamp}.log")
    
    logging.basicConfig(
        level=getattr(logging, LOGGING_CONFIG['level']),
        format=log_format,
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    return log_file

def signal_handler(signum, frame):
    """处理中断信号"""
    print("\n\n程序被用户中断，正在安全退出...")
    sys.exit(0)

def validate_dependencies():
    """检查必要的依赖"""
    try:
        import selenium
        import faker
        import pandas
        print("✓ 所有必要依赖已安装")
        return True
    except ImportError as e:
        print(f"✗ 缺少必要依赖: {e}")
        print("请运行: pip install -r requirements.txt")
        return False

def check_chromedriver():
    """检查ChromeDriver是否可用"""
    try:
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
        
        options = Options()
        options.add_argument('--headless')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        
        driver = webdriver.Chrome(options=options)
        driver.quit()
        print("✓ ChromeDriver 运行正常")
        return True
    except Exception as e:
        print(f"✗ ChromeDriver 问题: {e}")
        print("请确保已安装Chrome浏览器和ChromeDriver")
        print("或者运行: pip install webdriver-manager")
        return False

def main():
    """主函数"""
    # 设置信号处理
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    parser = argparse.ArgumentParser(
        description='批量注册NovelUpdates账号工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例用法:
  python run_registration.py --count 50                    # 注册50个账号
  python run_registration.py --count 100 --workers 5      # 使用5个并发线程
  python run_registration.py --count 10 --no-headless     # 显示浏览器窗口
  python run_registration.py --count 20 --delay 5         # 请求间隔5秒
  
注意事项:
  - 首次运行前请确保安装了Chrome浏览器
  - 建议并发数不要超过5，避免被网站限制
  - 生成的账号信息会保存到output目录
        """
    )
    
    parser.add_argument(
        '--count', 
        type=int, 
        default=10,
        help='注册账号数量 (默认: 10)'
    )
    
    parser.add_argument(
        '--workers', 
        type=int, 
        default=SCRAPING_CONFIG['max_workers'],
        help=f'并发工作线程数 (默认: {SCRAPING_CONFIG["max_workers"]})'
    )
    
    parser.add_argument(
        '--delay', 
        type=float, 
        default=SCRAPING_CONFIG['delay_between_requests'],
        help=f'请求间隔延迟(秒) (默认: {SCRAPING_CONFIG["delay_between_requests"]})'
    )
    
    parser.add_argument(
        '--no-headless', 
        action='store_true',
        help='显示浏览器窗口 (调试用)'
    )
    
    parser.add_argument(
        '--timeout', 
        type=int,
        default=SCRAPING_CONFIG['page_load_timeout'],
        help=f'页面加载超时时间(秒) (默认: {SCRAPING_CONFIG["page_load_timeout"]})'
    )
    
    parser.add_argument(
        '--retries',
        type=int,
        default=SCRAPING_CONFIG['max_retries'],
        help=f'每个账号最大重试次数 (默认: {SCRAPING_CONFIG["max_retries"]})'
    )
    
    parser.add_argument(
        '--check-only',
        action='store_true',
        help='仅检查环境和依赖，不执行注册'
    )
    
    parser.add_argument(
        '--auto-captcha',
        action='store_true',
        help='尝试自动处理reCAPTCHA checkbox（实验性功能）'
    )
    
    args = parser.parse_args()
    
    print("="*60)
    print("NovelUpdates 批量注册工具")
    print("="*60)
    
    # 环境检查
    print("\n正在检查运行环境...")
    
    if not validate_dependencies():
        sys.exit(1)
    
    if not check_chromedriver():
        print("\n尝试自动安装ChromeDriver...")
        try:
            from webdriver_manager.chrome import ChromeDriverManager
            ChromeDriverManager().install()
            print("✓ ChromeDriver 自动安装成功")
        except Exception as e:
            print(f"✗ 自动安装失败: {e}")
            sys.exit(1)
    
    if args.check_only:
        print("\n✓ 环境检查完成，所有依赖都已就绪")
        sys.exit(0)
    
    # 设置日志
    log_file = setup_logging()
    logger = logging.getLogger(__name__)
    
    # 配置参数
    config = {
        'register_url': WEBSITE_CONFIG['register_url'],
        'max_retries': args.retries,
        'delay_between_requests': args.delay,
        'timeout': args.timeout,
        'headless': not args.no_headless,
        'max_workers': args.workers,
        'manual_captcha': not args.auto_captcha,  # 默认手动，除非指定自动
        'captcha_timeout': 300
    }
    
    print(f"\n配置信息:")
    print(f"  目标网站: {config['register_url']}")
    print(f"  注册数量: {args.count}")
    print(f"  并发线程: {args.workers}")
    print(f"  请求延迟: {args.delay}秒")
    print(f"  显示浏览器: {'是' if not config['headless'] else '否'}")
    print(f"  最大重试: {args.retries}次")
    print(f"  验证码处理: {'自动尝试 + 手动备选' if args.auto_captcha else '纯手动'}")
    print(f"  日志文件: {log_file}")
    
    print(f"\n开始批量注册...")
    
    # 创建注册机器人
    bot = BatchRegistrationBot(config)
    
    try:
        # 执行批量注册
        bot.run_batch_registration(args.count, args.workers)
        
        # 输出结果摘要
        total_accounts = len(bot.successful_accounts) + len(bot.failed_accounts)
        if total_accounts > 0:
            success_rate = len(bot.successful_accounts) / total_accounts * 100
            print(f"\n" + "="*60)
            print(f"注册任务完成!")
            print(f"成功注册: {len(bot.successful_accounts)} 个账号")
            print(f"注册失败: {len(bot.failed_accounts)} 个账号")  
            print(f"成功率: {success_rate:.1f}%")
            print(f"结果文件保存在: {bot.exporter.output_dir}/ 目录")
            print(f"详细日志: {log_file}")
            print("="*60)
        else:
            print("\n未能注册任何账号，请检查网络连接和网站可用性")
            
    except KeyboardInterrupt:
        logger.info("用户中断程序")
        print("\n程序被用户中断")
    except Exception as e:
        logger.error(f"程序执行出错: {e}", exc_info=True)
        print(f"\n程序执行出错: {e}")
        print(f"详细错误信息请查看日志: {log_file}")
        sys.exit(1)

if __name__ == "__main__":
    main()