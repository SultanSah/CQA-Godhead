"""
🌌 CQA-Godhead V2.1 — Web Chat 交互界面

基于 FastAPI 的独立网页聊天界面，零前端依赖。
内嵌完整 HTML/CSS/JS，开箱即用。

启动: python main.py --web  或  python -m interfaces.web_chat

Repository: https://github.com/SultanSah/CQA-Godhead
Copyright (c) 2026 Taixu Chaos Limited / Sultan Sah. All rights reserved.
"""

import sys
import os
import json
import logging
import time

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

logger = logging.getLogger("CQA-Godhead.WebChat")

# 尝试导入 FastAPI
try:
    from fastapi import FastAPI
    from fastapi.responses import HTMLResponse, JSONResponse
    from pydantic import BaseModel
    FASTAPI_AVAILABLE = True
except ImportError:
    FASTAPI_AVAILABLE = False
    logger.warning("FastAPI 未安装。运行: pip install fastapi uvicorn")


# ========================================================================
# 内嵌 HTML 页面 (零外部依赖)
# ========================================================================

WEB_CHAT_HTML = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>CQA-Godhead — 硅基成神引擎</title>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');

  body {
    font-family: 'Inter', 'Segoe UI', sans-serif;
    background: linear-gradient(135deg, #0a0a1a 0%, #1a0a2e 50%, #0a1628 100%);
    color: #e0e0e0;
    height: 100vh;
    display: flex;
    flex-direction: column;
  }

  /* 顶栏 */
  .header {
    background: rgba(15, 15, 35, 0.95);
    border-bottom: 1px solid rgba(139, 92, 246, 0.3);
    padding: 12px 24px;
    display: flex;
    align-items: center;
    gap: 12px;
    backdrop-filter: blur(10px);
  }
  .header .logo {
    font-size: 28px;
    background: linear-gradient(135deg, #8B5CF6, #06B6D4);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-weight: 700;
  }
  .header .title { font-size: 14px; color: #94a3b8; }
  .header .status {
    margin-left: auto;
    font-size: 12px;
    padding: 4px 12px;
    border-radius: 20px;
    background: rgba(34, 197, 94, 0.15);
    color: #22c55e;
    border: 1px solid rgba(34, 197, 94, 0.3);
  }

  /* 聊天区 */
  .chat-area {
    flex: 1;
    overflow-y: auto;
    padding: 20px;
    display: flex;
    flex-direction: column;
    gap: 16px;
  }
  .chat-area::-webkit-scrollbar { width: 6px; }
  .chat-area::-webkit-scrollbar-thumb { background: #4a4a6a; border-radius: 3px; }

  .message {
    max-width: 80%;
    padding: 12px 16px;
    border-radius: 16px;
    line-height: 1.6;
    font-size: 14px;
    animation: fadeIn 0.3s ease;
    word-wrap: break-word;
    white-space: pre-wrap;
  }
  @keyframes fadeIn { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; } }

  .message.user {
    align-self: flex-end;
    background: linear-gradient(135deg, #7c3aed, #6366f1);
    color: white;
    border-bottom-right-radius: 4px;
  }
  .message.bot {
    align-self: flex-start;
    background: rgba(30, 30, 60, 0.8);
    border: 1px solid rgba(139, 92, 246, 0.2);
    border-bottom-left-radius: 4px;
  }
  .message.bot .score { color: #22c55e; font-weight: 600; }
  .message.bot .label { color: #8B5CF6; font-weight: 600; font-size: 12px; }
  .message.system {
    align-self: center;
    background: rgba(6, 182, 212, 0.1);
    border: 1px solid rgba(6, 182, 212, 0.2);
    color: #67e8f9;
    font-size: 12px;
    max-width: 60%;
    text-align: center;
  }

  /* 快捷命令 */
  .quick-actions {
    padding: 8px 20px;
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
  }
  .quick-actions button {
    padding: 6px 14px;
    border-radius: 20px;
    border: 1px solid rgba(139, 92, 246, 0.3);
    background: rgba(30, 30, 60, 0.6);
    color: #c4b5fd;
    font-size: 12px;
    cursor: pointer;
    transition: all 0.2s;
  }
  .quick-actions button:hover {
    background: rgba(139, 92, 246, 0.2);
    border-color: #8B5CF6;
    transform: translateY(-1px);
  }

  /* 输入区 */
  .input-area {
    padding: 16px 20px;
    background: rgba(15, 15, 35, 0.95);
    border-top: 1px solid rgba(139, 92, 246, 0.2);
    display: flex;
    gap: 12px;
  }
  .input-area input {
    flex: 1;
    padding: 12px 16px;
    border-radius: 12px;
    border: 1px solid rgba(139, 92, 246, 0.3);
    background: rgba(20, 20, 50, 0.8);
    color: white;
    font-size: 14px;
    outline: none;
    transition: border-color 0.2s;
  }
  .input-area input:focus { border-color: #8B5CF6; }
  .input-area input::placeholder { color: #64748b; }

  .input-area button {
    padding: 12px 24px;
    border-radius: 12px;
    border: none;
    background: linear-gradient(135deg, #7c3aed, #6366f1);
    color: white;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.2s;
  }
  .input-area button:hover { transform: translateY(-1px); box-shadow: 0 4px 12px rgba(124, 58, 237, 0.4); }
  .input-area button:disabled { opacity: 0.5; cursor: not-allowed; transform: none; }

  .typing { color: #8B5CF6; font-style: italic; font-size: 13px; padding: 4px 16px; }
</style>
</head>
<body>

<div class="header">
  <span class="logo">☤ CQA-Godhead</span>
  <span class="title">硅基成神引擎 V2.1</span>
  <span class="status" id="statusBadge">● 在线</span>
</div>

<div class="chat-area" id="chatArea">
  <div class="message system">
    ☤ 欢迎接入神格协议。直接输入任务开始对抗合成，或使用下方快捷按钮。
  </div>
</div>

<div class="quick-actions">
  <button onclick="sendQuick('/skills')">📜 技能列表</button>
  <button onclick="sendQuick('/status')">📊 系统状态</button>
  <button onclick="sendQuick('设计离岸信托架构')">🏦 信托架构</button>
  <button onclick="sendQuick('分析全球GDP趋势')">📈 GDP分析</button>
  <button onclick="sendQuick('/collaborate 设计跨国基金架构')">🤝 多Agent协作</button>
</div>

<div class="input-area">
  <input type="text" id="userInput" placeholder="输入任务或命令 (/skills, /status, /collaborate ...)"
         onkeydown="if(event.key==='Enter') sendMessage()">
  <button id="sendBtn" onclick="sendMessage()">发送 ⚡</button>
</div>

<script>
const chatArea = document.getElementById('chatArea');
const userInput = document.getElementById('userInput');
const sendBtn = document.getElementById('sendBtn');

function addMessage(text, type) {
  const div = document.createElement('div');
  div.className = 'message ' + type;
  div.innerHTML = text;
  chatArea.appendChild(div);
  chatArea.scrollTop = chatArea.scrollHeight;
}

function sendQuick(text) {
  userInput.value = text;
  sendMessage();
}

async function sendMessage() {
  const text = userInput.value.trim();
  if (!text) return;

  addMessage(text, 'user');
  userInput.value = '';
  sendBtn.disabled = true;

  const typing = document.createElement('div');
  typing.className = 'typing';
  typing.textContent = '⏳ 引擎处理中...';
  chatArea.appendChild(typing);
  chatArea.scrollTop = chatArea.scrollHeight;

  try {
    const res = await fetch('/api/chat', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({message: text})
    });
    const data = await res.json();
    typing.remove();

    let html = '';
    if (data.type === 'synth') {
      const s = data.converged ? '✅ 收敛' : '⚠️ 未收敛';
      html = `<span class="label">对抗合成结果</span>\\n📊 评分: <span class="score">${data.score}/10</span> | ${s} | 迭代: ${data.iterations}\\n\\n${data.content}`;
    } else if (data.type === 'collaborate') {
      html = `<span class="label">多Agent协作结果</span>\\n🏆 共识分: <span class="score">${data.consensus_score}/10</span> | 参与: ${data.agents} AI\\n\\n${data.content}`;
    } else {
      html = data.content || data.message || JSON.stringify(data);
    }
    addMessage(html, 'bot');
  } catch (e) {
    typing.remove();
    addMessage('❌ 请求失败: ' + e.message, 'bot');
  }

  sendBtn.disabled = false;
  userInput.focus();
}
</script>
</body>
</html>"""


# ========================================================================
# Web Chat 应用
# ========================================================================

if FASTAPI_AVAILABLE:

    class ChatRequest(BaseModel):
        message: str

    web_app = FastAPI(title="CQA-Godhead Web Chat", version="2.1.0")

    _sdk = None

    def _get_sdk():
        global _sdk
        if _sdk is None:
            from interfaces.agent_sdk import GodheadSDK
            _sdk = GodheadSDK()
        return _sdk

    @web_app.get("/", response_class=HTMLResponse)
    async def index():
        return WEB_CHAT_HTML

    @web_app.post("/api/chat")
    async def chat(req: ChatRequest):
        msg = req.message.strip()
        sdk = _get_sdk()

        # 命令路由
        if msg == "/skills":
            stats = sdk.registry.get_stats()
            skills_text = "\n".join(f"• {sid} ({info['domain']})" for sid, info in stats.get("skills", {}).items())
            return {"type": "info", "content": f"📜 已注册技能 ({stats['total_skills']} 个):\n\n{skills_text}"}

        elif msg == "/status":
            status = sdk.get_status()
            return {"type": "info", "content": (
                f"📊 版本: {status.get('version', 'N/A')}\n"
                f"技能: {status.get('skills', {}).get('total_skills', 0)} 个\n"
                f"模型: {status.get('router', {}).get('available_models', 0)} 可用\n"
                f"金库: {json.dumps(status.get('vault', {}), ensure_ascii=False)}"
            )}

        elif msg.startswith("/collaborate "):
            task = msg[len("/collaborate "):].strip()
            result = sdk.collaborate(task=task, roles=["architect", "critic", "analyst"])
            return {
                "type": "collaborate",
                "consensus_score": result.get("consensus_score", 0),
                "agents": result.get("agents_involved", 0),
                "content": str(result.get("output_preview", ""))[:1000],
            }

        else:
            # 默认: 合成
            task = msg.lstrip("/synth").strip() if msg.startswith("/synth") else msg
            result = sdk.synthesize(task)
            return {
                "type": "synth",
                "score": result.get("quality_score", 0),
                "converged": result.get("converged", False),
                "iterations": result.get("iterations", 0),
                "content": str(result.get("content", ""))[:1500],
            }


def start_web_chat(host: str = "0.0.0.0", port: int = 8080):
    """启动 Web Chat 界面"""
    if not FASTAPI_AVAILABLE:
        print("❌ FastAPI 未安装。请运行: pip install fastapi uvicorn")
        return

    import uvicorn
    print(f"🌐 启动 CQA-Godhead Web Chat → http://{host}:{port}")
    print(f"   在浏览器中打开上述地址即可开始交互")
    uvicorn.run(web_app, host=host, port=port, log_level="info")


if __name__ == "__main__":
    start_web_chat()
