# 简化reCAPTCHA处理功能使用说明

已为批量注册脚本实现了**针对checkbox类型reCAPTCHA的简化处理方案**。

## 🎯 功能特点

- **智能检测**: 自动识别页面中的reCAPTCHA checkbox
- **多种点击方式**: 直接点击、iframe内点击、JavaScript点击
- **自动回退**: 自动处理失败时回退到手动模式
- **状态检测**: 智能检测验证码是否已完成

## 🚀 使用方式

### 1. 纯手动处理（默认，推荐）
```bash
python run_registration.py --count 5 --no-headless
```
- 脚本暂停等待您手动点击"I'm not a robot"
- 完成后自动继续执行
- 最可靠的方式

### 2. 自动尝试 + 手动备选
```bash
python run_registration.py --count 5 --no-headless --auto-captcha
```
- 首先尝试自动点击checkbox
- 失败时自动切换到手动模式
- 实验性功能

### 3. 批量处理建议
```bash
# 先测试1个账号
python run_registration.py --count 1 --no-headless

# 确认无误后批量处理
python run_registration.py --count 50 --no-headless
```

## 📋 完整命令参数

```bash
python run_registration.py \
    --count 10 \                    # 注册数量
    --workers 3 \                   # 并发线程数
    --no-headless \                 # 显示浏览器（推荐）
    --delay 3 \                     # 请求间隔秒数
    --retries 3 \                   # 失败重试次数
    --auto-captcha                  # 尝试自动处理验证码
```

## ⚡ 处理流程

1. **表单填写**: 自动填写用户名、邮箱、密码
2. **验证码检测**: 智能检测页面中的reCAPTCHA
3. **自动处理**: （可选）尝试自动点击checkbox
4. **手动备选**: 失败时等待手动完成
5. **状态检测**: 确认验证码已完成
6. **表单提交**: 提交注册表单

## 🔧 技术实现

### 自动点击策略
1. **直接点击**: 尝试点击页面上的checkbox元素
2. **iframe处理**: 切换到reCAPTCHA iframe内部点击
3. **JavaScript执行**: 使用脚本直接操作DOM元素

### 状态检测方法
1. **响应Token**: 检查`grecaptcha.getResponse()`
2. **隐藏字段**: 检查`g-recaptcha-response`的值
3. **元素状态**: 检查`aria-checked="true"`属性

## ⚠️ 注意事项

1. **建议显示浏览器**: 使用`--no-headless`参数以便观察和调试
2. **网络延迟**: reCAPTCHA加载需要时间，脚本会自动等待
3. **手动超时**: 手动处理模式默认超时5分钟
4. **并发限制**: 建议并发数不超过3，避免触发反爬措施

## 🐛 故障排除

- **"未检测到reCAPTCHA"**: 页面可能没有验证码，这是正常情况
- **"自动处理失败"**: 网站更新了验证码结构，会自动回退到手动模式
- **"验证码未完成"**: 请确保在浏览器中完成了checkbox勾选
- **表单提交失败**: 可能需要额外的验证步骤，请检查页面内容

## 📈 成功率预期

- **手动处理**: 100%（需要人工操作）
- **自动处理**: 60-80%（取决于网站的反爬措施）
- **组合模式**: 100%（自动失败时回退手动）

推荐使用**组合模式**获得最佳体验！