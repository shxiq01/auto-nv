import time
import json
import csv
import threading
import random
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, WebDriverException
import logging
from typing import Dict, List, Optional
from user_generator import UserDataGenerator
from account_exporter import AccountExporter
from simple_captcha_handler import SimpleCaptchaHandler

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('registration.log'),
        logging.StreamHandler()
    ]
)

class BatchRegistrationBot:
    def __init__(self, config: Dict):
        self.config = config
        self.register_url = config.get('register_url', 'https://www.novelupdates.com/register/')
        self.max_retries = config.get('max_retries', 3)
        self.delay_between_requests = config.get('delay_between_requests', 2)
        self.timeout = config.get('timeout', 10)
        self.headless = config.get('headless', True)
        
        self.successful_accounts = []
        self.failed_accounts = []
        self.user_generator = UserDataGenerator()
        self.exporter = AccountExporter()
        
        # 初始化简化验证码处理器
        captcha_timeout = config.get('captcha_timeout', 300)
        self.captcha_handler = SimpleCaptchaHandler(timeout=captcha_timeout)
        self.manual_captcha = config.get('manual_captcha', True)
        
        self.lock = threading.Lock()
        
    def create_driver(self) -> webdriver.Chrome:
        """创建Chrome驱动实例"""
        options = Options()
        
        if self.headless:
            options.add_argument('--headless')
        
        # 通用选项
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-gpu')
        options.add_argument('--window-size=1920,1080')
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        # 随机User-Agent
        user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        ]
        options.add_argument(f'--user-agent={random.choice(user_agents)}')
        
        try:
            driver = webdriver.Chrome(options=options)
            driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            return driver
        except Exception as e:
            logging.error(f"创建驱动失败: {e}")
            raise
    
    def register_single_account(self, user_data: Dict[str, str]) -> bool:
        """注册单个账号"""
        driver = None
        try:
            driver = self.create_driver()
            driver.get(self.register_url)
            
            # 等待页面加载
            WebDriverWait(driver, self.timeout).until(
                EC.presence_of_element_located((By.TAG_NAME, "form"))
            )
            
            # 填写表单字段 - 根据NovelUpdates实际页面结构调整选择器
            form_fields = {
                'username': ['input[name="user_login"]', 'input[id="user_login"]'],
                'email': ['input[name="user_email"]', 'input[id="user_email"]'],
                'password': ['input[name="pass1"]', 'input[id="pass1"]'],
                'confirmPassword': ['input[name="pass2"]', 'input[id="pass2"]']
            }
            
            # 尝试多个选择器来定位元素
            for field_name, selectors in form_fields.items():
                field_filled = False
                for selector in selectors:
                    try:
                        element = WebDriverWait(driver, 3).until(
                            EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                        )
                        element.clear()
                        element.send_keys(user_data[field_name])
                        field_filled = True
                        logging.info(f"成功填写字段 {field_name} 使用选择器 {selector}")
                        break
                    except TimeoutException:
                        continue
                
                if not field_filled:
                    logging.warning(f"未能找到字段: {field_name}")
                    return False
            
            # 添加随机延迟模拟人类行为
            time.sleep(random.uniform(1, 3))
            
            # 处理reCAPTCHA checkbox验证
            logging.info("检查reCAPTCHA验证码...")
            
            if self.manual_captcha:
                # 手动处理模式
                captcha_solved = self.captcha_handler.wait_for_manual_solve(driver, timeout=300)
            else:
                # 尝试自动点击checkbox
                captcha_solved = self.captcha_handler.handle_recaptcha_checkbox(driver)
                
                # 如果自动处理失败，回退到手动处理
                if not captcha_solved:
                    logging.warning("自动处理验证码失败，切换到手动模式")
                    captcha_solved = self.captcha_handler.wait_for_manual_solve(driver, timeout=300)

            # 只有在验证码处理成功的情况下才提交表单
            if not captcha_solved:
                logging.error("验证码未完成，跳过提交")
                return False
            
            # 查找并点击提交按钮
            submit_selectors = [
                'input[name="wp-submit"]',
                'input[id="wp-submit"]',
                'input[type="submit"]',
                'button[type="submit"]'
            ]
            
            submitted = False
            for selector in submit_selectors:
                try:
                    submit_btn = WebDriverWait(driver, 3).until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                    )
                    submit_btn.click()
                    submitted = True
                    logging.info(f"点击提交按钮: {selector}")
                    break
                except TimeoutException:
                    continue
            
            if not submitted:
                logging.error("未找到提交按钮")
                return False
            
            # 等待页面响应并检查结果
            time.sleep(3)
            
            # 检查是否注册成功 - 根据实际情况调整检查逻辑
            success_indicators = [
                "registration successful",
                "welcome",
                "account created", 
                "check your email",
                "registered successfully"
            ]
            
            error_indicators = [
                "error",
                "username already exists",
                "email already exists", 
                "invalid",
                "failed"
            ]
            
            page_source = driver.page_source.lower()
            
            # 检查错误信息
            for error in error_indicators:
                if error in page_source:
                    logging.error(f"注册失败: 检测到错误 '{error}'")
                    return False
            
            # 检查成功信息
            for success in success_indicators:
                if success in page_source:
                    logging.info(f"注册成功: 检测到成功信息 '{success}'")
                    return True
            
            # 如果URL发生变化，可能表示注册成功
            current_url = driver.current_url
            if current_url != self.register_url and "register" not in current_url.lower():
                logging.info("注册成功: URL已变化")
                return True
            
            # 默认认为成功（可根据实际情况调整）
            logging.info("注册状态未明确，假设成功")
            return True
            
        except Exception as e:
            logging.error(f"注册账号时出错: {e}")
            return False
        
        finally:
            if driver:
                try:
                    driver.quit()
                except:
                    pass
    
    def register_account_with_retry(self, user_data: Dict[str, str]) -> bool:
        """带重试机制的账号注册"""
        for attempt in range(self.max_retries):
            try:
                logging.info(f"尝试注册账号 {user_data['username']} (第 {attempt + 1}/{self.max_retries} 次)")
                
                if self.register_single_account(user_data):
                    with self.lock:
                        self.successful_accounts.append(user_data)
                    logging.info(f"账号 {user_data['username']} 注册成功")
                    return True
                
                if attempt < self.max_retries - 1:
                    time.sleep(self.delay_between_requests * (attempt + 1))  # 递增延迟
                    
            except Exception as e:
                logging.error(f"注册尝试 {attempt + 1} 失败: {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(self.delay_between_requests * (attempt + 1))
        
        # 所有尝试都失败
        with self.lock:
            user_data['failure_reason'] = "所有重试都失败"
            self.failed_accounts.append(user_data)
        logging.error(f"账号 {user_data['username']} 注册最终失败")
        return False
    
    def run_batch_registration(self, count: int, max_workers: int = 3):
        """运行批量注册"""
        logging.info(f"开始批量注册 {count} 个账号，使用 {max_workers} 个工作线程")
        
        # 生成用户数据
        users = self.user_generator.generate_batch_users(count)
        
        # 使用线程池进行并发注册
        import concurrent.futures
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = []
            
            for user_data in users:
                future = executor.submit(self.register_account_with_retry, user_data)
                futures.append(future)
                
                # 添加延迟以避免过于频繁的请求
                time.sleep(self.delay_between_requests)
            
            # 等待所有任务完成
            concurrent.futures.wait(futures)
        
        logging.info(f"批量注册完成。成功: {len(self.successful_accounts)}, 失败: {len(self.failed_accounts)}")
        
        # 导出结果到文件
        if self.successful_accounts or self.failed_accounts:
            try:
                files_created = self.exporter.export_all_formats(self.successful_accounts, self.failed_accounts)
                logging.info("账号信息已导出到以下文件:")
                for format_type, filepath in files_created.items():
                    logging.info(f"  {format_type}: {filepath}")
                
                # 打印摘要
                self.exporter.print_summary(self.successful_accounts, self.failed_accounts)
                
            except Exception as e:
                logging.error(f"导出账号信息失败: {e}")

# 配置文件
DEFAULT_CONFIG = {
    'register_url': 'https://www.novelupdates.com/register/',
    'max_retries': 3,
    'delay_between_requests': 2,
    'timeout': 10,
    'headless': True,  # 设为 False 可以看到浏览器操作过程
    'max_workers': 3   # 并发线程数
}

def main():
    """主函数"""
    # 可以通过命令行参数或配置文件修改这些设置
    import argparse
    
    parser = argparse.ArgumentParser(description='批量注册账号工具')
    parser.add_argument('--count', type=int, default=100, help='注册账号数量')
    parser.add_argument('--workers', type=int, default=3, help='并发工作线程数')
    parser.add_argument('--headless', action='store_true', default=True, help='无头模式运行')
    parser.add_argument('--delay', type=float, default=2.0, help='请求间隔延迟(秒)')
    
    args = parser.parse_args()
    
    config = DEFAULT_CONFIG.copy()
    config.update({
        'headless': args.headless,
        'delay_between_requests': args.delay,
        'max_workers': args.workers
    })
    
    bot = BatchRegistrationBot(config)
    
    try:
        bot.run_batch_registration(args.count, args.workers)
    except KeyboardInterrupt:
        logging.info("用户中断程序")
    except Exception as e:
        logging.error(f"程序执行出错: {e}")
    
    # 输出最终结果文件路径
    if hasattr(bot, 'exporter') and (bot.successful_accounts or bot.failed_accounts):
        print(f"\n注册结果已保存到 {bot.exporter.output_dir} 目录中")
        print("包含的文件格式: JSON、CSV、Excel、纯文本凭据")

if __name__ == "__main__":
    main()