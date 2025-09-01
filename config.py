"""
配置文件 - 批量注册脚本配置
"""

# 网站配置
WEBSITE_CONFIG = {
    'register_url': 'https://www.novelupdates.com/register/',
    'timeout': 15,  # 页面加载超时时间(秒)
}

# 表单字段选择器配置 - 根据实际网页调整
FORM_SELECTORS = {
    'username': [
        'input[name="username"]',
        'input[id="username"]', 
        'input[name="user_login"]',
        'input[placeholder*="username" i]',
        'input[placeholder*="用户名" i]'
    ],
    'email': [
        'input[name="email"]',
        'input[id="email"]',
        'input[type="email"]',
        'input[placeholder*="email" i]',
        'input[placeholder*="邮箱" i]'
    ],
    'password': [
        'input[name="password"]',
        'input[id="password"]',
        'input[type="password"]:first-of-type',
        'input[placeholder*="password" i]',
        'input[placeholder*="密码" i]'
    ],
    'confirmPassword': [
        'input[name="confirmPassword"]',
        'input[name="password_confirmation"]',
        'input[name="confirm_password"]',
        'input[id="confirm_password"]',
        'input[type="password"]:last-of-type',
        'input[placeholder*="confirm" i]',
        'input[placeholder*="确认" i]'
    ],
    'submit': [
        'input[type="submit"]',
        'button[type="submit"]',
        'button:contains("Register")',
        'button:contains("Sign up")',
        'button:contains("注册")',
        'button:contains("提交")',
        '.submit-btn',
        '#submit',
        '.register-btn',
        '.signup-btn'
    ]
}

# 注册成功/失败检测配置
SUCCESS_INDICATORS = [
    "registration successful",
    "welcome",
    "account created",
    "check your email",
    "registered successfully",
    "注册成功",
    "欢迎",
    "账号创建成功",
    "请查收邮件"
]

ERROR_INDICATORS = [
    "error",
    "username already exists",
    "email already exists",
    "invalid",
    "failed",
    "用户名已存在",
    "邮箱已存在",
    "注册失败",
    "错误",
    "无效"
]

# 爬虫配置
SCRAPING_CONFIG = {
    'max_retries': 3,           # 最大重试次数
    'delay_between_requests': 2, # 请求间延迟(秒)
    'max_workers': 3,           # 并发线程数
    'headless': True,           # 是否无头模式
    'page_load_timeout': 15,    # 页面加载超时
    'implicit_wait': 5,         # 隐式等待时间
}

# 用户数据生成配置
USER_DATA_CONFIG = {
    'password_min_length': 8,
    'password_max_length': 16,
    'locale': 'en_US',  # 可选: zh_CN, en_US 等
}

# 输出配置
OUTPUT_CONFIG = {
    'output_dir': 'output',
    'save_formats': ['json', 'csv', 'excel', 'txt'],  # 保存的文件格式
    'include_failed_accounts': True,  # 是否包含失败账号信息
}

# 验证码配置
CAPTCHA_CONFIG = {
    'enabled': True,                    # 是否启用验证码处理
    'method': 'manual',                 # 处理方式: 'manual', '2captcha', 'anticaptcha'
    'api_key': '',                      # 验证码服务API密钥 (如果使用付费服务)
    'manual_timeout': 300,              # 手动处理超时时间(秒)
    'service_timeout': 300,             # 服务处理超时时间(秒)
    'max_solve_attempts': 3,            # 最大解决尝试次数
}

# 2captcha服务配置
TWOCAPTCHA_CONFIG = {
    'api_key': '',                      # 在这里填入您的2captcha API密钥
    'service_url': 'http://2captcha.com',
    'soft_id': None,                    # 可选: 软件ID
    'min_score': 0.3,                   # reCAPTCHA v3 最小分数
}

# 日志配置
LOGGING_CONFIG = {
    'level': 'INFO',  # DEBUG, INFO, WARNING, ERROR
    'log_file': 'registration.log',
    'max_log_size_mb': 10,
    'backup_count': 5,
}