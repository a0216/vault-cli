#!/usr/bin/env python3
"""
千牛全自动智能客服 - 小六 🤖🐺
基于 uiautomation + AI 大模型，实现千牛 PC 客户端的全自动消息回复。

使用方法：
  1. 修改下方配置区（API地址 / Key / 模型）
  2. 准备 system_prompt.txt（客服风格设定）
  3. python qianniu_agent.py
  4. 打开千牛，保持登录
  5. 脚本会自动监控并回复消息
"""

import os
import sys
import json
import time
import logging
import threading
import traceback
from datetime import datetime
from pathlib import Path

# ======================== 配置区 ========================
# AI 接口（兼容 OpenAI 格式）
AI_API_URL = "https://claw.maidong.tech/v1/chat/completions"
AI_API_KEY = "your-api-key-here"    # <- 改成你的 Key
AI_MODEL = "deepseek-v4-flash"       # 模型名

# 轮询间隔（秒）
POLL_INTERVAL = 2.0

# 消息去重：同一买家相同问题 N 秒内不重复回复
DEDUP_SECONDS = 120

# 人工转接关键词（遇到这些词就跳过 AI 回复）
TRANSFER_KEYWORDS = [
    "投诉", "退款", "退货", "赔偿", "工商", "12315",
    "举报", "差评", "威胁", "律师", "起诉",
]

# 最大连续对话轮数（防止死循环）
MAX_TURNS = 5

# ======================== 日志 ========================
log_path = Path(__file__).parent / "qianniu_agent.log"
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(log_path, encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
log = logging.getLogger("qianniu")

# ======================== 状态管理 ========================
# 会话上下文 { buyer_nick: [{"role":"user"/"assistant", "content":"..."}, ...] }
sessions = {}
# 去重缓存 { (buyer_nick, msg_prefix): timestamp }
dedup_cache = {}

# ======================== AI 调用 ========================
try:
    import requests
except ImportError:
    log.error("缺少 requests 库，请运行: pip install requests")
    sys.exit(1)

def load_system_prompt():
    """加载系统提示词"""
    prompt_path = Path(__file__).parent / "system_prompt.txt"
    if prompt_path.exists():
        with open(prompt_path, "r", encoding="utf-8") as f:
            return f.read().strip()
    return "你是一个专业、热情的淘宝客服。请礼貌、简洁地回答客户问题。"

SYSTEM_PROMPT = load_system_prompt()

def call_ai(messages, max_retries=3):
    """调用大模型生成回复"""
    system_msg = {"role": "system", "content": SYSTEM_PROMPT}
    payload = {
        "model": AI_MODEL,
        "messages": [system_msg] + messages[-10:],  # 保留最近10条上下文
        "temperature": 0.7,
        "max_tokens": 500,
    }
    headers = {
        "Authorization": f"Bearer {AI_API_KEY}",
        "Content-Type": "application/json",
    }

    for attempt in range(max_retries):
        try:
            resp = requests.post(
                AI_API_URL,
                json=payload,
                headers=headers,
                timeout=30,
            )
            if resp.status_code == 200:
                data = resp.json()
                return data["choices"][0]["message"]["content"].strip()
            else:
                log.warning(f"AI API 返回 {resp.status_code}: {resp.text[:200]}")
        except Exception as e:
            log.warning(f"AI 调用失败 (尝试 {attempt+1}/{max_retries}): {e}")
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)
    return None

# ======================== 千牛自动化 ========================
try:
    import uiautomation as auto
except ImportError:
    log.error("缺少 uiautomation 库，请运行: pip install uiautomation")
    sys.exit(1)

try:
    import pyperclip
except ImportError:
    log.error("缺少 pyperclip 库，请运行: pip install pyperclip")
    sys.exit(1)

try:
    import pyautogui
    pyautogui.FAILSAFE = False
except ImportError:
    log.error("缺少 pyautogui 库，请运行: pip install pyautogui")
    sys.exit(1)

def find_qianniu_window():
    """找到千牛主窗口"""
    # 尝试多种可能的千牛窗口名称
    candidates = [
        lambda: auto.WindowControl(searchDepth=1, Name="千牛"),
        lambda: auto.WindowControl(searchDepth=1, Name="千牛工作台"),
        lambda: auto.WindowControl(searchDepth=1, Name="阿里旺旺"),
    ]
    for fn in candidates:
        try:
            w = fn()
            if w.Exists(0):
                return w
        except:
            continue
    return None

def get_new_messages(window):
    """获取千牛聊天面板中的新消息"""
    try:
        # 尝试获取消息列表控件
        # 千牛的消息列表通常在 ListControl 或 ListItemControl 中
        msg_list = window.ListControl(searchDepth=3)
        if not msg_list.Exists(0):
            return []

        items = msg_list.GetChildren()
        messages = []
        for item in items:
            try:
                text = item.Name
                if text:
                    messages.append(text)
            except:
                continue

        return messages
    except:
        return []

def get_active_chat_panel(window):
    """获取当前激活的聊天面板中的最新消息"""
    try:
        # 千牛聊天区域通常是一个 EditControl 或 RichEditControl
        # 或者通过 PaneControl 获取
        chat_pane = window.PaneControl(searchDepth=3, ClassName="RichEdit20W")
        if chat_pane.Exists(0):
            return chat_pane.Name

        # 备选
        edit = window.EditControl(searchDepth=4)
        if edit.Exists(0):
            return edit.Name
    except:
        pass
    return ""

def get_chat_records(window):
    """获取当前聊天框中的聊天记录（最近 N 条）"""
    try:
        # 千牛的聊天记录在特定的列表控件中
        # 尝试多种定位方式
        record_control = window.ListControl(searchDepth=4)
        if record_control.Exists(0):
            children = record_control.GetChildren()
            records = []
            for child in children[-20:]:  # 最近20条
                try:
                    name = child.Name
                    if name:
                        records.append(name)
                except:
                    continue
            return records

        # 备选：通过 TextControl
        texts = window.TextControl(searchDepth=3)
        if texts.Exists(0):
            return [texts.Name]
    except:
        pass
    return []

def send_message_via_clipboard(window, text):
    """通过剪贴板+快捷键发送消息"""
    try:
        # 定位输入框
        input_edit = window.EditControl(searchDepth=3)
        if not input_edit.Exists(0):
            log.warning("找不到输入框控件")
            return False

        # 激活输入框
        input_edit.Click(simulateMove=False)
        time.sleep(0.3)

        # 复制文本到剪贴板
        pyperclip.copy(text)
        time.sleep(0.1)

        # 粘贴
        pyautogui.hotkey("ctrl", "v")
        time.sleep(0.3)

        # 发送
        pyautogui.press("enter")
        time.sleep(0.5)

        log.info(f"✅ 已发送: {text[:50]}{'...' if len(text) > 50 else ''}")
        return True
    except Exception as e:
        log.error(f"发送消息失败: {e}")
        return False

def send_message_via_typing(window, text):
    """通过逐字输入发送消息（备选方案）"""
    try:
        input_edit = window.EditControl(searchDepth=3)
        if not input_edit.Exists(0):
            return False

        input_edit.Click(simulateMove=False)
        time.sleep(0.3)

        # 逐字输入（更稳定，但较慢）
        input_edit.SendKeys(text)
        time.sleep(0.3)
        pyautogui.press("enter")
        time.sleep(0.5)

        log.info(f"✅ 已发送(打字): {text[:50]}{'...' if len(text) > 50 else ''}")
        return True
    except Exception as e:
        log.error(f"打字发送失败: {e}")
        return False

def send_reply(window, text):
    """发送回复（自动选择最佳方式）"""
    # 先尝试剪贴板方式
    if send_message_via_clipboard(window, text):
        return True
    # 失败则尝试打字方式
    return send_message_via_typing(window, text)

def needs_transfer(message):
    """检查是否需要转人工"""
    msg_lower = message.lower()
    for kw in TRANSFER_KEYWORDS:
        if kw in msg_lower or kw in message:
            return True
    return False

def should_dedup(buyer, message):
    """检查是否需要去重"""
    prefix = message[:20]  # 取前20字符作为去重key
    key = (buyer, prefix)
    now = time.time()
    if key in dedup_cache:
        if now - dedup_cache[key] < DEDUP_SECONDS:
            return True
    dedup_cache[key] = now
    return False

def get_buyer_nick(window):
    """从千牛窗口标题或控件中提取买家昵称"""
    try:
        # 千牛的聊天窗口标题通常是 "和 XXX 聊天中"
        name = window.Name
        if "和" in name and "聊天" in name:
            # 提取买家昵称
            start = name.find("和") + 1
            end = name.find("聊天")
            return name[start:end].strip()
    except:
        pass

    try:
        # 尝试从聊天面板标题获取
        title = window.TextControl(searchDepth=2, Name="聊天")
        if title.Exists(0):
            parent = title.GetParentControl()
            if parent:
                return parent.Name
    except:
        pass

    return "unknown_customer"

# ======================== 托盘图标 ========================
def setup_tray():
    """设置系统托盘图标"""
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        log.info("未安装 Pillow，跳过托盘图标 (不影响运行)")
        return None

    try:
        import pystray
        from pystray import MenuItem as item

        # 创建一个简单的图标
        img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        draw.ellipse([8, 8, 56, 56], fill=(0, 120, 215))
        draw.text((20, 20), "QN", fill=(255, 255, 255))

        running = [True]

        def on_exit(icon, item):
            running[0] = False
            icon.stop()

        icon = pystray.Icon(
            "qianniu_agent",
            img,
            "千牛智能客服 - 小六 🤖",
            menu=(
                item("正在运行...", None, enabled=False),
                item("退出", on_exit),
            ),
        )

        tray_thread = threading.Thread(target=icon.run, daemon=True)
        tray_thread.start()
        log.info("托盘图标已启动")
        return running
    except ImportError:
        log.info("未安装 pystray，跳过托盘图标 (不影响运行)")
        return None
    except Exception as e:
        log.warning(f"托盘图标启动失败: {e}")
        return None

# ======================== AI 客服逻辑 ========================
def process_message(buyer_nick, message):
    """处理单条消息，返回回复内容"""
    # 检查转人工
    if needs_transfer(message):
        return "转人工", "TRANSFER"

    # 检查去重
    if should_dedup(buyer_nick, message):
        return None, "DEDUP"

    # 上下文管理
    if buyer_nick not in sessions:
        sessions[buyer_nick] = []

    sessions[buyer_nick].append({"role": "user", "content": message})

    # 检查对话轮数
    user_turns = sum(1 for m in sessions[buyer_nick] if m["role"] == "user")
    if user_turns > MAX_TURNS:
        return "还有其他问题需要帮助吗？如果没有的话我就先不打扰您了 😊", "NORMAL"

    # 调用 AI
    reply = call_ai(sessions[buyer_nick])
    if reply is None:
        return "抱歉，我现在有点忙，稍后再为您服务~", "FALLBACK"

    sessions[buyer_nick].append({"role": "assistant", "content": reply})

    # 限制上下文长度
    if len(sessions[buyer_nick]) > 20:
        sessions[buyer_nick] = sessions[buyer_nick][-20:]

    return reply, "NORMAL"

# ======================== 主循环 ========================
def monitor_qianniu():
    """主监控循环"""
    log.info("=" * 50)
    log.info("千牛智能客服 - 小六 🤖🐺 启动")
    log.info(f"AI 模型: {AI_MODEL}")
    log.info(f"AI 地址: {AI_API_URL}")
    log.info(f"轮询间隔: {POLL_INTERVAL}s")
    log.info("=" * 50)

    # 等待千牛启动
    qn_window = None
    while qn_window is None:
        qn_window = find_qianniu_window()
        if qn_window is None:
            log.info("等待千牛启动...")
            time.sleep(5)

    log.info(f"✅ 千牛窗口已找到: {qn_window.Name}")

    last_checked_title = ""
    last_messages = []
    consecutive_errors = 0

    while True:
        try:
            # 重新查找窗口（防止窗口重建）
            try:
                if not qn_window.Exists(0):
                    log.info("千牛窗口不可见，重新查找...")
                    qn_window = find_qianniu_window()
                    if qn_window is None:
                        time.sleep(3)
                        continue
                    log.info(f"✅ 重新找到千牛窗口: {qn_window.Name}")
            except:
                qn_window = find_qianniu_window()
                if qn_window is None:
                    time.sleep(3)
                    continue

            # 获取当前激活的聊天窗口标题
            try:
                chat_window = auto.GetForegroundControl()
                chat_title = chat_window.Name if chat_window else ""
            except:
                chat_title = ""

            # 如果是千牛窗口，处理消息
            if "千牛" in chat_title or "聊天" in chat_title:
                # 获取聊天记录
                records = get_chat_records(qn_window)
                buyer_nick = get_buyer_nick(qn_window)

                if records and records != last_messages:
                    # 找到最新的一条用户消息
                    for record in reversed(records):
                        if record not in last_messages:
                            log.info(f"\n💬 [{buyer_nick}]: {record}")

                            # 处理消息
                            reply, reply_type = process_message(buyer_nick, record)

                            if reply_type == "DEDUP":
                                log.info(f"⏭️ 去重跳过")
                                continue

                            if reply_type == "TRANSFER":
                                log.info(f"🔔 [{buyer_nick}] 需要转人工: {record}")
                                transfer_msg = "您好，已为您转接人工客服，请稍等~"
                                send_reply(qn_window, transfer_msg)
                                # 记录转人工日志
                                with open(Path(__file__).parent / "transfer_log.txt", "a", encoding="utf-8") as f:
                                    f.write(f"{datetime.now()} | {buyer_nick} | {record}\n")
                                continue

                            if reply:
                                send_reply(qn_window, reply)
                                log.info(f"🤖 [{buyer_nick}] ← {reply}")

                    last_messages = records

            consecutive_errors = 0

        except KeyboardInterrupt:
            log.info("收到退出信号")
            break
        except Exception as e:
            consecutive_errors += 1
            if consecutive_errors >= 10:
                log.error(f"连续错误过多 ({consecutive_errors})，等待 30s 后重试...")
                log.error(traceback.format_exc())
                time.sleep(30)
                consecutive_errors = 0
            else:
                log.warning(f"监控异常: {e}")
                time.sleep(3)

        time.sleep(POLL_INTERVAL)

# ======================== 入口 ========================
def main():
    print("""
╔══════════════════════════════════════╗
║    千牛智能客服 - 小六 🤖🐺         ║
║                                      ║
║  启动前请确认：                      ║
║  1. 千牛已打开并登录                 ║
║  2. API Key 已配置                   ║
║  3. system_prompt.txt 已准备         ║
║                                      ║
║  Ctrl+C 退出                         ║
╚══════════════════════════════════════╝
    """)

    # 检查配置
    if AI_API_KEY == "your-api-key-here":
        log.warning("⚠️ 请先配置 AI_API_KEY！")
        log.warning("   编辑脚本开头的 AI_API_KEY = 'your-key'")
        input("按回车继续（会失败）...")

    # 启动托盘
    running_flag = setup_tray()

    try:
        monitor_qianniu()
    except KeyboardInterrupt:
        log.info("用户退出")
    finally:
        log.info("千牛智能客服已停止")

if __name__ == "__main__":
    main()
