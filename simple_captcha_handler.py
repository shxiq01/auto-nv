"""
简化的reCAPTCHA处理器 - 专门针对checkbox类型
"""

import time
import logging
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from typing import Optional

class SimpleCaptchaHandler:
    def __init__(self, timeout: int = 30):
        self.timeout = timeout
        self.logger = logging.getLogger(__name__)
    
    def handle_recaptcha_checkbox(self, driver: webdriver.Chrome) -> bool:
        """
        处理reCAPTCHA checkbox类型验证码
        
        Args:
            driver: selenium webdriver实例
            
        Returns:
            bool: 是否成功处理验证码
        """
        try:
            self.logger.info("检测reCAPTCHA checkbox...")
            
            # 等待reCAPTCHA iframe加载
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "iframe[src*='recaptcha']"))
            )
            
            # 方案1: 直接尝试点击checkbox
            success = self._try_direct_click(driver)
            if success:
                return True
            
            # 方案2: 切换到iframe并点击
            success = self._try_iframe_click(driver)
            if success:
                return True
                
            # 方案3: JavaScript点击
            success = self._try_javascript_click(driver)
            if success:
                return True
                
            self.logger.error("所有checkbox点击方案都失败")
            return False
            
        except TimeoutException:
            self.logger.info("未检测到reCAPTCHA")
            return True  # 没有验证码，视为成功
        except Exception as e:
            self.logger.error(f"处理reCAPTCHA时出错: {e}")
            return False
    
    def _try_direct_click(self, driver: webdriver.Chrome) -> bool:
        """尝试直接点击checkbox"""
        try:
            self.logger.info("尝试直接点击checkbox...")
            
            # 常见的checkbox选择器
            checkbox_selectors = [
                "div.recaptcha-checkbox-border",
                "div.recaptcha-checkbox-checkmark", 
                "span.recaptcha-checkbox",
                "[role='checkbox']",
                ".g-recaptcha iframe"
            ]
            
            for selector in checkbox_selectors:
                try:
                    checkbox = WebDriverWait(driver, 3).until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                    )
                    checkbox.click()
                    self.logger.info(f"成功点击checkbox: {selector}")
                    
                    # 等待验证完成
                    time.sleep(3)
                    return self._check_captcha_solved(driver)
                    
                except TimeoutException:
                    continue
                    
            return False
            
        except Exception as e:
            self.logger.error(f"直接点击失败: {e}")
            return False
    
    def _try_iframe_click(self, driver: webdriver.Chrome) -> bool:
        """尝试切换到iframe并点击"""
        try:
            self.logger.info("尝试iframe内点击...")
            
            # 查找reCAPTCHA iframe
            iframes = driver.find_elements(By.CSS_SELECTOR, "iframe[src*='recaptcha']")
            
            for iframe in iframes:
                try:
                    # 切换到iframe
                    driver.switch_to.frame(iframe)
                    
                    # 查找并点击checkbox
                    checkbox_selectors = [
                        "div.recaptcha-checkbox-border",
                        "span.recaptcha-checkbox",
                        "[role='checkbox']"
                    ]
                    
                    for selector in checkbox_selectors:
                        try:
                            checkbox = WebDriverWait(driver, 3).until(
                                EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                            )
                            checkbox.click()
                            self.logger.info(f"在iframe中成功点击: {selector}")
                            
                            # 切换回主页面
                            driver.switch_to.default_content()
                            time.sleep(3)
                            
                            return self._check_captcha_solved(driver)
                            
                        except TimeoutException:
                            continue
                    
                    # 切换回主页面
                    driver.switch_to.default_content()
                    
                except Exception as e:
                    self.logger.error(f"iframe处理错误: {e}")
                    # 确保切换回主页面
                    driver.switch_to.default_content()
                    continue
            
            return False
            
        except Exception as e:
            self.logger.error(f"iframe点击失败: {e}")
            # 确保切换回主页面
            driver.switch_to.default_content()
            return False
    
    def _try_javascript_click(self, driver: webdriver.Chrome) -> bool:
        """尝试使用JavaScript点击"""
        try:
            self.logger.info("尝试JavaScript点击...")
            
            # JavaScript点击方案
            scripts = [
                # 直接点击checkbox
                """
                var checkbox = document.querySelector('div.recaptcha-checkbox-border');
                if (checkbox) { checkbox.click(); return true; }
                return false;
                """,
                
                # 通过角色属性查找
                """
                var checkbox = document.querySelector('[role="checkbox"]');
                if (checkbox) { checkbox.click(); return true; }
                return false;
                """,
                
                # iframe内点击
                """
                var iframe = document.querySelector('iframe[src*="recaptcha"]');
                if (iframe) {
                    var doc = iframe.contentDocument || iframe.contentWindow.document;
                    var checkbox = doc.querySelector('div.recaptcha-checkbox-border');
                    if (checkbox) { checkbox.click(); return true; }
                }
                return false;
                """
            ]
            
            for script in scripts:
                try:
                    result = driver.execute_script(script)
                    if result:
                        self.logger.info("JavaScript点击成功")
                        time.sleep(3)
                        return self._check_captcha_solved(driver)
                except Exception as e:
                    self.logger.debug(f"JavaScript脚本执行失败: {e}")
                    continue
            
            return False
            
        except Exception as e:
            self.logger.error(f"JavaScript点击失败: {e}")
            return False
    
    def _check_captcha_solved(self, driver: webdriver.Chrome) -> bool:
        """检查验证码是否已解决"""
        try:
            # 方法1: 检查响应token
            response = driver.execute_script("""
                try {
                    return grecaptcha.getResponse();
                } catch(e) {
                    return '';
                }
            """)
            
            if response and len(response) > 10:
                self.logger.info("检测到reCAPTCHA响应token")
                return True
            
            # 方法2: 检查隐藏字段
            try:
                response_elem = driver.find_element(By.ID, "g-recaptcha-response")
                response_value = response_elem.get_attribute("value")
                if response_value and len(response_value) > 10:
                    self.logger.info("检测到隐藏字段响应")
                    return True
            except:
                pass
            
            # 方法3: 检查checkbox状态
            try:
                checkbox = driver.find_element(By.CSS_SELECTOR, "[aria-checked='true']")
                if checkbox:
                    self.logger.info("检测到checkbox已勾选")
                    return True
            except:
                pass
            
            self.logger.info("验证码尚未完成")
            return False
            
        except Exception as e:
            self.logger.error(f"检查验证码状态失败: {e}")
            return False
    
    def wait_for_manual_solve(self, driver: webdriver.Chrome, timeout: int = 300) -> bool:
        """等待用户手动完成验证码"""
        self.logger.info("=== 等待手动完成reCAPTCHA验证 ===")
        self.logger.info("请在浏览器中点击 'I'm not a robot' checkbox")
        
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            if self._check_captcha_solved(driver):
                self.logger.info("检测到验证码已完成")
                return True
            
            time.sleep(2)
            
            # 每30秒提示进度
            elapsed = int(time.time() - start_time)
            if elapsed % 30 == 0:
                remaining = timeout - elapsed
                self.logger.info(f"等待中... 剩余时间: {remaining}秒")
        
        self.logger.error("手动验证超时")
        return False