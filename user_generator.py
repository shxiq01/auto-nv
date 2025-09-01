import random
import string
from faker import Faker
from typing import List, Dict
import uuid

class UserDataGenerator:
    def __init__(self, locale='en_US'):
        self.fake = Faker(locale)
        self.used_usernames = set()
        self.used_emails = set()
    
    def generate_username(self) -> str:
        """生成唯一的用户名"""
        while True:
            # 多种用户名生成策略
            strategies = [
                lambda: f"{self.fake.first_name().lower()}{random.randint(1000, 9999)}",
                lambda: f"{self.fake.last_name().lower()}{random.randint(100, 999)}",
                lambda: f"user_{uuid.uuid4().hex[:8]}",
                lambda: f"{self.fake.word()}{random.randint(10, 999)}",
                lambda: ''.join(random.choices(string.ascii_lowercase, k=8)) + str(random.randint(10, 99))
            ]
            
            username = random.choice(strategies)()
            if username not in self.used_usernames:
                self.used_usernames.add(username)
                return username
    
    def generate_email(self) -> str:
        """生成唯一的邮箱地址"""
        while True:
            # 使用多个邮箱域名提高真实性
            domains = [
                'gmail.com', 'yahoo.com', 'hotmail.com', 'outlook.com', 
                'protonmail.com', '163.com', 'qq.com', 'example.com'
            ]
            
            local_part = f"{self.fake.user_name()}{random.randint(1, 999)}"
            domain = random.choice(domains)
            email = f"{local_part}@{domain}"
            
            if email not in self.used_emails:
                self.used_emails.add(email)
                return email
    
    def generate_password(self, min_length=8, max_length=16) -> str:
        """生成安全密码"""
        length = random.randint(min_length, max_length)
        
        # 确保密码包含各种字符类型
        password = []
        password.append(random.choice(string.ascii_uppercase))  # 至少一个大写字母
        password.append(random.choice(string.ascii_lowercase))  # 至少一个小写字母
        password.append(random.choice(string.digits))           # 至少一个数字
        password.append(random.choice('!@#$%^&*()'))           # 至少一个特殊字符
        
        # 填充剩余长度
        all_chars = string.ascii_letters + string.digits + '!@#$%^&*()'
        for _ in range(length - 4):
            password.append(random.choice(all_chars))
        
        # 随机打乱顺序
        random.shuffle(password)
        return ''.join(password)
    
    def generate_user_data(self) -> Dict[str, str]:
        """生成完整的用户注册数据"""
        password = self.generate_password()
        
        return {
            'username': self.generate_username(),
            'email': self.generate_email(),
            'password': password,
            'confirmPassword': password,  # 确认密码与密码相同
            # 可选的额外信息
            'first_name': self.fake.first_name(),
            'last_name': self.fake.last_name(),
            'full_name': self.fake.name(),
            'phone': self.fake.phone_number()
        }
    
    def generate_batch_users(self, count: int) -> List[Dict[str, str]]:
        """批量生成用户数据"""
        users = []
        for _ in range(count):
            users.append(self.generate_user_data())
        return users

# 测试用例
if __name__ == "__main__":
    generator = UserDataGenerator()
    
    # 生成单个用户
    user = generator.generate_user_data()
    print("单个用户样例:")
    for key, value in user.items():
        print(f"{key}: {value}")
    
    print("\n" + "="*50 + "\n")
    
    # 批量生成5个用户作为示例
    users = generator.generate_batch_users(5)
    print("批量用户样例:")
    for i, user in enumerate(users, 1):
        print(f"用户 {i}: {user['username']} | {user['email']}")