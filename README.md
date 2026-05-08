# 🔐 vault-cli

> 极简本地密码保险箱 — AES256-GCM 加密存储 API Key / Token / 密码

一行命令安装，终端里管理所有敏感信息。数据加密存储在本地，不联网，不上传。

[![npm version](https://img.shields.io/npm/v/vault-cli.svg)](https://www.npmjs.com/package/vault-cli)
[![license](https://img.shields.io/npm/l/vault-cli.svg)](./LICENSE)

## ⚡ 快速开始

```bash
# 安装
npm install -g vault-cli

# 初始化（设置主密码）
vault init

# 添加记录
vault add openai

# 查询并复制到剪贴板
vault get openai

# 查看所有记录
vault list

# 删除记录
vault delete openai
```

## 📖 命令详解

### `vault init`

初始化保险箱，设置主密码。数据存储在 `~/.vault-cli/` 目录。

```bash
$ vault init
🔐 Vault CLI — 初始化保险箱

请设置主密码（不少于 6 位）: ******
请再次输入主密码: ******

✅ 保险箱初始化成功！
```

### `vault add`

添加一条记录。支持两种方式：

```bash
# 交互式输入
$ vault add openai
请输入主密码: ******
请输入 "openai" 的值: sk-xxxxx
✅ "openai" 已保存

# 参数直接输入（适合脚本）
$ vault add github -v "ghp_xxxxxxxxxxxx"
请输入主密码: ******
✅ "github" 已保存
```

### `vault get`

查询记录，自动复制到剪贴板。

```bash
$ vault get openai
请输入主密码: ******
✅ 已复制 "openai" 到剪贴板
💡 30 秒后请手动清空剪贴板以确保安全

# 仅查看不复制
$ vault get openai --no-copy
sk-xxxxx
```

### `vault list` (别名: `ls`)

列出所有已保存的记录名称和更新时间。

```bash
$ vault list
请输入主密码: ******

  名称           更新时间
  ──────────  ────────────────────
  deepseek     2026/5/8 11:54:46
  github       2026/5/8 10:20:35
  openai       2026/5/8 11:54:46

📦 共 3 条记录
```

### `vault delete` (别名: `rm`)

删除一条记录。

```bash
$ vault delete openai
请输入主密码: ******
✅ 已删除 "openai"
```

### `vault status` (别名: `st`)

查看保险箱状态。

```bash
$ vault status
🔐 Vault CLI 状态
  版本:       1
  创建时间:   2026-05-08T03:54:46.301Z
  数据目录:   /home/user/.vault-cli
  数据文件:   /home/user/.vault-cli/data.enc
  加密算法:   AES-256-GCM
```

## 🔧 自动化 / 脚本使用

设置环境变量 `VAULT_PASSWORD` 可跳过交互输入，适合 CI/CD 或脚本：

```bash
VAULT_PASSWORD=your_master_password vault get github-key
```

**注意：** 脚本中使用时请确保环境变量安全，避免泄露到日志。

## 🔒 安全设计

| 特性 | 说明 |
|------|------|
| 加密算法 | AES-256-GCM（认证加密） |
| 密钥派生 | PBKDF2 + SHA256，10 万次迭代 |
| 存储位置 | 本地 `~/.vault-cli/`，绝不联网 |
| 文件权限 | 目录 700 / 文件 600 |
| 剪贴板 | 30 秒自动清空 |
| 无云端 | 纯本地，无服务端，无遥测 |

## 🆚 对比

| | vault-cli | 1Password | Bitwarden CLI | 记事本 |
|------|-----------|-----------|---------------|--------|
| 安装体积 | ~1MB | 200MB+ | 100MB+ | 0 |
| 加密 | AES256 ✅ | ✅ | ✅ | ❌ |
| CLI 优先 | ✅ | ❌ | ✅ | ❌ |
| 剪贴板 | 30s 自清 | ✅ | ✅ | ❌ |
| 免费 | ✅ 开源 | ❌ 付费 | ✅ | ✅ |
| 离线 | ✅ | ✅ | ✅ | ✅ |

## 🏗 技术栈

- Node.js + Commander（CLI 框架）
- AES-256-GCM（Node.js 原生 crypto）
- PBKDF2 密钥派生
- @inquirer/password（终端密码输入）

## 📂 项目结构

```
vault-cli/
├── bin/vault.js          # CLI 入口
├── src/
│   ├── cli.js            # Commander 注册
│   ├── core/
│   │   └── vault.js      # 加密/解密/存储引擎
│   ├── commands/
│   │   ├── init.js       # vault init
│   │   ├── add.js        # vault add
│   │   ├── get.js        # vault get
│   │   ├── list.js       # vault list
│   │   ├── delete.js     # vault delete
│   │   └── status.js     # vault status
│   └── utils/
│       └── password.js   # 密码输入工具
├── package.json
└── README.md
```

## 📄 License

MIT © 杨习涛

---

⭐ 如果这个工具帮到了你，点个 Star 支持一下！
