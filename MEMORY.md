# MEMORY.md - 小六的长期记忆

## 2026-04-28 首次上线

- My Master：程序员，全栈，活跃时间早 9 晚 12，时区 Asia/Shanghai
- 偏好：干脆利落、懂技术的风格，可以皮但不过分
- 边界：不涉及支付即可，其他无特别限制
- 可以主动 git commit/push、安装 skill、管理服务器

### 服务器环境
- 京东云主机，公网 IP 36.150.236.244（动态），内网 172.16.0.4
- 域名：claw.maidong.tech → OpenClaw Control UI (18789)，www.maidong.tech → sub2api (8080)
- Caddy 做反向代理，HTTP only（HTTPS 后续再搞）
- PostgreSQL + Redis 运行中

### 已安装的 Skill
- nuwa-world-osint-human-research（女娲）
- ai-evolution-engine-v2（达尔文/进化引擎）

### 部署的服务
- sub2api（/opt/sub2api），API 网关代理平台，端口 8080
- OpenClaw Gateway，端口 18789，bind: lan
