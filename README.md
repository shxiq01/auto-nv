# NovelUpdates 批量注册工具

这是一个用于批量注册NovelUpdates账号的自动化工具，主要用于测试和开发目的。

## 功能特性

- ✅ 批量生成真实感用户数据（用户名、邮箱、密码）
- ✅ 多线程并发注册提高效率
- ✅ 智能重试机制处理网络问题
- ✅ 多种文件格式导出（JSON、CSV、Excel、TXT）
- ✅ 详细的日志记录和进度监控
- ✅ 可配置的参数设置
- ✅ 环境检查和依赖管理
- ✅ **智能reCAPTCHA处理** - 支持自动点击和手动备选模式

## 安装环境

### 1. 安装Python依赖

```bash
pip3 install -r requirements.txt
```

### 2. 安装Chrome浏览器

确保系统已安装Google Chrome浏览器。

### 3. 自动安装ChromeDriver（推荐）

程序会自动下载和配置ChromeDriver，无需手动安装。

## 使用方法

### 基本用法

```bash
# 注册10个账号（默认）
python3 run_registration.py

# 注册50个账号
python3 run_registration.py --count 50

# 使用5个并发线程注册100个账号
python3 run_registration.py --count 100 --workers 5
```

### 高级选项

```bash
# 显示浏览器窗口（调试模式）
python3 run_registration.py --count 10 --no-headless

# 设置请求间隔为5秒
python3 run_registration.py --count 20 --delay 5

# 设置最大重试次数为5次
python3 run_registration.py --count 30 --retries 5

# 仅检查环境，不执行注册
python3 run_registration.py --check-only
```

### 完整参数列表

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--count` | 注册账号数量 | 10 |
| `--workers` | 并发线程数 | 3 |
| `--delay` | 请求间隔(秒) | 2 |
| `--timeout` | 页面加载超时(秒) | 15 |
| `--retries` | 每个账号最大重试次数 | 3 |
| `--no-headless` | 显示浏览器窗口 | False |
| `--auto-captcha` | 尝试自动处理reCAPTCHA | False |
| `--check-only` | 仅检查环境 | False |

## 🤖 reCAPTCHA 人机验证处理

本工具支持智能处理 reCAPTCHA checkbox 类型的人机验证，提供多种处理模式：

### 处理模式

#### 1. 纯手动处理（默认，推荐）
```bash
python3 run_registration.py --count 5 --no-headless
```
- 脚本暂停等待您手动点击"I'm not a robot"
- 完成后自动继续执行
- **最可靠的方式，成功率100%**

#### 2. 自动尝试 + 手动备选
```bash
python3 run_registration.py --count 5 --no-headless --auto-captcha
```
- 首先尝试自动点击checkbox
- 失败时自动切换到手动模式
- 实验性功能，成功率60-80%

#### 3. 批量处理建议
```bash
# 先测试1个账号确认流程
python3 run_registration.py --count 1 --no-headless

# 确认无误后批量处理
python3 run_registration.py --count 50 --no-headless
```

### 技术实现

#### 自动处理策略
1. **直接点击**: 尝试点击页面上的checkbox元素
2. **iframe处理**: 切换到reCAPTCHA iframe内部点击
3. **JavaScript执行**: 使用脚本直接操作DOM元素

#### 状态检测方法
1. **响应Token**: 检查`grecaptcha.getResponse()`
2. **隐藏字段**: 检查`g-recaptcha-response`的值
3. **元素状态**: 检查`aria-checked="true"`属性

### 处理流程
1. **表单填写**: 自动填写用户名、邮箱、密码
2. **验证码检测**: 智能检测页面中的reCAPTCHA
3. **自动处理**: （可选）尝试自动点击checkbox
4. **手动备选**: 失败时等待手动完成
5. **状态检测**: 确认验证码已完成
6. **表单提交**: 提交注册表单

### 注意事项
- **建议显示浏览器**: 使用`--no-headless`参数以便观察和调试
- **网络延迟**: reCAPTCHA加载需要时间，脚本会自动等待
- **手动超时**: 手动处理模式默认超时5分钟
- **并发限制**: 建议并发数不超过3，避免触发反爬措施

## 输出文件

程序运行后会在 `output/` 目录生成以下文件：

### 账号信息文件
- `complete_accounts_YYYYMMDD_HHMMSS.json` - 完整账号信息（JSON格式）
- `successful_accounts_YYYYMMDD_HHMMSS.csv` - 成功注册账号（CSV格式）
- `accounts_report_YYYYMMDD_HHMMSS.xlsx` - Excel报告（包含汇总信息）
- `credentials_YYYYMMDD_HHMMSS.txt` - 纯文本凭据列表
- `credentials_YYYYMMDD_HHMMSS.json` - JSON格式凭据

### 日志文件
- `logs/registration_YYYYMMDD_HHMMSS.log` - 详细运行日志

## 配置文件

可以修改 `config.py` 文件来调整程序行为：

```python
# 网站配置
WEBSITE_CONFIG = {
    'register_url': 'https://www.novelupdates.com/register/',
    'timeout': 15,
}

# 爬虫配置
SCRAPING_CONFIG = {
    'max_retries': 3,
    'delay_between_requests': 2,
    'max_workers': 3,
    'headless': True,
}
```

## 文件结构

```
auto-nv/
├── run_registration.py      # 主程序入口
├── batch_register.py        # 批量注册核心逻辑
├── user_generator.py        # 用户数据生成器
├── account_exporter.py      # 账号信息导出器
├── config.py               # 配置文件
├── requirements.txt        # Python依赖
├── README.md              # 使用说明
├── output/                # 输出文件目录
│   ├── *.json
│   ├── *.csv
│   ├── *.xlsx
│   └── *.txt
└── logs/                  # 日志文件目录
    └── *.log
```

## 故障排除

### 1. 依赖安装问题

```bash
# 升级pip
pip3 install --upgrade pip

# 重新安装依赖
pip3 install -r requirements.txt --force-reinstall
```

### 2. ChromeDriver问题

```bash
# 检查Chrome版本
google-chrome --version

# 手动安装webdriver-manager
pip3 install webdriver-manager
```

### 3. 网站访问问题

- 检查网络连接
- 确认目标网站可正常访问
- 适当增加 `--delay` 参数避免请求过于频繁

### 4. 注册失败率高

- 降低并发数（`--workers`）
- 增加请求间隔（`--delay`）
- 增加重试次数（`--retries`）
- 使用 `--no-headless` 查看具体问题

### 5. reCAPTCHA 相关问题

```bash
# 常见问题及解决方案

# "未检测到reCAPTCHA" - 正常情况，页面可能没有验证码
# "自动处理失败" - 网站更新了验证码结构，会自动回退到手动模式
# "验证码未完成" - 请确保在浏览器中完成了checkbox勾选
# "表单提交失败" - 可能需要额外的验证步骤，请检查页面内容

# 建议的调试步骤
python3 run_registration.py --count 1 --no-headless --auto-captcha
```

## 注意事项

⚠️ **重要提醒**：

1. **仅用于测试目的** - 此工具仅供网站测试和开发使用
2. **遵守网站条款** - 使用前请确保符合目标网站的服务条款
3. **合理使用频率** - 避免对目标网站造成过大压力
4. **reCAPTCHA处理** - 支持自动和手动两种模式，推荐手动模式确保成功率
5. **账号安全** - 生成的测试账号信息请妥善保管

## 技术支持

如果遇到问题，请检查：

1. **运行环境**（Python 3.7+ 推荐 Python 3.8+）
2. **依赖安装完整性** - 使用 `pip3 install -r requirements.txt`
3. **网络连接状态** - 确保可以访问目标网站
4. **目标网站可用性** - 检查 NovelUpdates 是否正常运行
5. **日志文件中的错误信息** - 查看 `logs/` 目录下的详细日志
6. **reCAPTCHA 问题** - 建议使用 `--no-headless` 参数观察浏览器行为

## 更新日志

### v1.0.0
- 初始版本发布
- 基础批量注册功能
- 多格式文件导出
- 配置化参数管理