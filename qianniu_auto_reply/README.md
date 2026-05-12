# 千牛全自动智能客服 - 小六 🤖🐺

## 架构

```
买家 → 千牛客户端 → Python 脚本（监控消息）→ OpenClaw/大模型 → 生成回复 → 千牛客户端 自动发送
```

## 运行环境

- Windows 10/11
- Python 3.8+
- 千牛 PC 客户端（保持登录+后台运行）
- 网络通畅（需要访问大模型 API）

## 快速开始

### 1. 安装 Python 依赖

```bash
# 在 Windows 上打开 cmd 或 PowerShell
pip install uiautomation pyautogui pyperclip pillow requests
```

### 2. 下载脚本

把 `qianniu_agent.py` 放到任意目录。

### 3. 配置大模型 API

编辑脚本开头的配置区域：

```python
# 配置区 —— 按需修改
AI_API_URL = "https://claw.maidong.tech/v1/chat/completions"  # 你的 OpenClaw API 地址
AI_API_KEY = "your-api-key-here"                               # API Key
AI_MODEL = "deepseek-v4-flash"                                 # 模型名称
```

如果你没有 OpenClaw 的 API Key，也可以用其他兼容 OpenAI 格式的 API：
- DeepSeek 官方：`https://api.deepseek.com`
- 通义千问：`https://dashscope.aliyuncs.com/compatible-mode/v1`

### 4. 准备系统提示词

编辑 `system_prompt.txt`（和脚本同目录），写入你的店铺客服风格提示词。示例：

```
你是淘宝店铺 "XXX" 的客服，需要热情、专业地回答客户问题。

店铺信息：
- 主营：XXXX
- 发货时间：下单后48小时内
- 退货政策：7天无理由

回答规则：
1. 对价格问题，告知具体价格或引导看商品页
2. 对发货问题，告知48小时内发货
3. 遇到投诉或退款问题，礼貌转人工
4. 不要承诺具体到货时间
5. 不要泄露客户隐私信息
```

### 5. 运行

```bash
python qianniu_agent.py
```

脚本会最小化到系统托盘。右键托盘图标可退出。

### 6. 开千牛

正常打开千牛，保持登录。脚本会自动监控消息弹窗。

## 日志

日志文件 `qianniu_agent.log` 和脚本同目录，可以查看运行状态和对话历史。

## 安全提醒

- 脚本只在本地运行，消息不会经过第三方服务器
- AI 回复建议先在少量对话中测试，确认没问题再放开
- 建议设置关键词过滤，涉及退款/投诉的话自动转人工
