"""
🌌 CQA-Godhead V4.0 — Web 管理控制台 (Admin Console)

集成自主意识仪表盘 + 训练控制台 + 进化日志 + 对话交互 + 多平台管理。

V4.0 升级:
  - 意识仪表盘: 实时显示 AI 意识状态、成长曲线
  - 能力雷达图: Canvas 绘制的能力评估
  - 训练控制台: 设定/管理训练目标
  - 进化日志: 展示 AI 自主进化决策和执行记录
  - 工具监控: 实时工具调用统计
  - 多平台通信: 管理 14 个通信平台连接状态
  - 对话交互: 保留并升级原有对话功能
  - Agent 任务: V4.0 真正的 Agent 执行能力

启动: python main.py --web  或  python main.py --admin

Project: CQA-Godhead
Copyright (c) 2026 Taixu Chaos Limited / Sultan Sah. All rights reserved.
"""

import sys
import os
import json
import logging
import time
from contextlib import asynccontextmanager

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

logger = logging.getLogger("CQA-Godhead.WebConsole")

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
# V4.0 管理控制台 HTML (零外部依赖)
# ========================================================================

WEB_CONSOLE_HTML = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>CQA-Godhead V4.0 — 神格管理控制台</title>
<meta name="description" content="CQA-Godhead V4.0 Silicon Deity Engine — Autonomous Consciousness Admin Console">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }

  :root {
    --bg-primary: #0a0e1a;
    --bg-secondary: #111827;
    --bg-card: rgba(17, 24, 39, 0.8);
    --bg-glass: rgba(255, 255, 255, 0.03);
    --border-glass: rgba(255, 255, 255, 0.08);
    --text-primary: #e2e8f0;
    --text-secondary: #94a3b8;
    --text-muted: #64748b;
    --accent-purple: #8b5cf6;
    --accent-blue: #3b82f6;
    --accent-cyan: #06b6d4;
    --accent-green: #10b981;
    --accent-amber: #f59e0b;
    --accent-rose: #f43f5e;
    --gradient-primary: linear-gradient(135deg, #8b5cf6 0%, #3b82f6 50%, #06b6d4 100%);
    --gradient-card: linear-gradient(135deg, rgba(139,92,246,0.1) 0%, rgba(59,130,246,0.05) 100%);
    --shadow-glow: 0 0 30px rgba(139, 92, 246, 0.15);
    --radius-lg: 16px;
    --radius-md: 10px;
  }

  body {
    font-family: 'Inter', -apple-system, sans-serif;
    background: var(--bg-primary);
    color: var(--text-primary);
    min-height: 100vh;
    overflow-x: hidden;
  }

  /* --- Header --- */
  .header {
    background: linear-gradient(180deg, rgba(139,92,246,0.15) 0%, transparent 100%);
    border-bottom: 1px solid var(--border-glass);
    padding: 16px 24px;
    display: flex; align-items: center; gap: 16px;
    backdrop-filter: blur(20px);
    position: sticky; top: 0; z-index: 100;
  }
  .header-logo {
    width: 40px; height: 40px;
    background: var(--gradient-primary);
    border-radius: 12px;
    display: flex; align-items: center; justify-content: center;
    font-size: 20px;
    box-shadow: var(--shadow-glow);
  }
  .header-title { font-size: 18px; font-weight: 700; }
  .header-version {
    font-size: 11px;
    background: var(--gradient-primary);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    font-weight: 600;
  }
  .header-status {
    margin-left: auto;
    display: flex; align-items: center; gap: 8px;
    font-size: 13px; color: var(--text-secondary);
  }
  .status-dot {
    width: 8px; height: 8px; border-radius: 50%;
    animation: pulse 2s ease-in-out infinite;
  }
  .status-dot.active { background: var(--accent-green); }
  .status-dot.dormant { background: var(--accent-amber); }
  .status-dot.error { background: var(--accent-rose); }
  @keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.4; } }

  /* --- Tab Navigation --- */
  .tabs {
    display: flex; gap: 4px;
    padding: 8px 24px;
    background: var(--bg-secondary);
    border-bottom: 1px solid var(--border-glass);
    overflow-x: auto;
  }
  .tab {
    padding: 8px 16px;
    border-radius: 8px;
    font-size: 13px; font-weight: 500;
    color: var(--text-secondary);
    cursor: pointer;
    transition: all 0.2s;
    white-space: nowrap;
    border: none; background: none;
  }
  .tab:hover { background: var(--bg-glass); color: var(--text-primary); }
  .tab.active {
    background: rgba(139,92,246,0.15);
    color: var(--accent-purple);
    font-weight: 600;
  }

  /* --- Main Layout --- */
  .main { padding: 20px 24px; max-width: 1400px; margin: 0 auto; }
  .panel { display: none; }
  .panel.active { display: block; }

  /* --- Cards --- */
  .card {
    background: var(--bg-card);
    border: 1px solid var(--border-glass);
    border-radius: var(--radius-lg);
    padding: 20px;
    margin-bottom: 16px;
    backdrop-filter: blur(10px);
  }
  .card-title {
    font-size: 14px; font-weight: 600;
    color: var(--text-secondary);
    margin-bottom: 12px;
    display: flex; align-items: center; gap: 8px;
  }
  .card-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 16px; }

  /* --- Stats --- */
  .stat-row { display: flex; gap: 16px; margin-bottom: 16px; flex-wrap: wrap; }
  .stat-box {
    flex: 1; min-width: 150px;
    background: var(--gradient-card);
    border: 1px solid var(--border-glass);
    border-radius: var(--radius-md);
    padding: 16px;
    text-align: center;
  }
  .stat-value {
    font-size: 28px; font-weight: 700;
    background: var(--gradient-primary);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
  }
  .stat-label { font-size: 12px; color: var(--text-muted); margin-top: 4px; }

  /* --- Radar Chart Container --- */
  #radarCanvas {
    width: 100%; max-width: 350px;
    margin: 0 auto; display: block;
  }

  /* --- Chat --- */
  .chat-container { display: flex; flex-direction: column; height: calc(100vh - 180px); }
  .chat-messages {
    flex: 1; overflow-y: auto; padding: 16px 0;
    display: flex; flex-direction: column; gap: 12px;
  }
  .msg {
    max-width: 80%; padding: 12px 16px;
    border-radius: 16px; font-size: 14px; line-height: 1.6;
    animation: fadeIn 0.3s ease;
  }
  @keyframes fadeIn { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: none; } }
  .msg-user {
    align-self: flex-end;
    background: linear-gradient(135deg, var(--accent-purple), var(--accent-blue));
    color: white; border-bottom-right-radius: 4px;
  }
  .msg-ai {
    align-self: flex-start;
    background: var(--bg-card); border: 1px solid var(--border-glass);
    border-bottom-left-radius: 4px;
  }
  .chat-input-row { display: flex; gap: 8px; padding-top: 12px; }
  .chat-input {
    flex: 1; padding: 12px 16px;
    background: var(--bg-card); border: 1px solid var(--border-glass);
    border-radius: 12px; color: var(--text-primary); font-size: 14px;
    outline: none; transition: border-color 0.2s;
    font-family: 'Inter', sans-serif;
  }
  .chat-input:focus { border-color: var(--accent-purple); }
  .btn {
    padding: 10px 20px;
    background: var(--gradient-primary);
    border: none; border-radius: 10px;
    color: white; font-weight: 600; font-size: 14px;
    cursor: pointer; transition: all 0.2s;
    font-family: 'Inter', sans-serif;
  }
  .btn:hover { opacity: 0.9; transform: translateY(-1px); }
  .btn:disabled { opacity: 0.5; cursor: not-allowed; }
  .btn-sm { padding: 6px 14px; font-size: 12px; border-radius: 8px; }
  .btn-outline {
    background: transparent; border: 1px solid var(--accent-purple);
    color: var(--accent-purple);
  }

  /* --- Training Goals --- */
  .goal-item {
    background: var(--gradient-card);
    border: 1px solid var(--border-glass);
    border-radius: var(--radius-md);
    padding: 14px; margin-bottom: 10px;
  }
  .goal-title { font-weight: 600; font-size: 14px; margin-bottom: 6px; }
  .goal-progress {
    height: 6px; background: rgba(255,255,255,0.05);
    border-radius: 3px; overflow: hidden; margin-top: 8px;
  }
  .goal-progress-bar {
    height: 100%; border-radius: 3px;
    background: var(--gradient-primary);
    transition: width 0.5s ease;
  }

  /* --- Evolution Log --- */
  .evo-item {
    display: flex; gap: 12px; padding: 10px 0;
    border-bottom: 1px solid var(--border-glass);
    font-size: 13px;
  }
  .evo-icon { font-size: 18px; flex-shrink: 0; }
  .evo-domain { color: var(--accent-cyan); font-weight: 500; }

  /* --- Platform Grid --- */
  .platform-item {
    display: flex; align-items: center; gap: 10px;
    padding: 10px 14px;
    background: var(--bg-glass);
    border: 1px solid var(--border-glass);
    border-radius: var(--radius-md);
    font-size: 13px;
  }
  .platform-icon { font-size: 16px; }

  /* --- Responsive --- */
  @media (max-width: 768px) {
    .stat-row { flex-direction: column; }
    .main { padding: 12px; }
    .header { padding: 12px 16px; }
    .tabs { padding: 8px 12px; }
  }
</style>
</head>
<body>

<!-- Header -->
<header class="header" id="mainHeader">
  <div class="header-logo">🧠</div>
  <div>
    <div class="header-title">CQA-Godhead</div>
    <div class="header-version">V4.0 Silicon Deity Engine</div>
  </div>
  <div class="header-status">
    <div class="status-dot dormant" id="statusDot"></div>
    <span id="statusText">初始化中...</span>
  </div>
</header>

<!-- Tabs -->
<nav class="tabs">
  <button class="tab active" onclick="switchTab('dashboard')">🏠 仪表盘</button>
  <button class="tab" onclick="switchTab('training')">🎯 训练</button>
  <button class="tab" onclick="switchTab('evolution')">🧬 进化日志</button>
  <button class="tab" onclick="switchTab('chat')">💬 对话</button>
  <button class="tab" onclick="switchTab('agent')">🤖 Agent</button>
  <button class="tab" onclick="switchTab('tools')">🔧 工具</button>
  <button class="tab" onclick="switchTab('platforms')">🌐 平台</button>
</nav>

<!-- Main Content -->
<main class="main">

  <!-- Dashboard Panel -->
  <div class="panel active" id="panel-dashboard">
    <div class="stat-row" id="dashboardStats"></div>
    <div class="card-grid">
      <div class="card">
        <div class="card-title">📊 能力雷达图</div>
        <canvas id="radarCanvas" width="350" height="350"></canvas>
      </div>
      <div class="card">
        <div class="card-title">🎯 活跃训练目标</div>
        <div id="activeGoals"><p style="color:var(--text-muted)">暂无训练目标</p></div>
      </div>
    </div>
    <div class="card">
      <div class="card-title">🧬 最近进化决策</div>
      <div id="recentDecisions"><p style="color:var(--text-muted)">暂无进化记录</p></div>
    </div>
  </div>

  <!-- Training Panel -->
  <div class="panel" id="panel-training">
    <div class="card">
      <div class="card-title">🎯 设定训练目标</div>
      <div style="display:flex;gap:8px">
        <input class="chat-input" id="trainInput" placeholder="例: 掌握Python高级编程和机器学习">
        <button class="btn" onclick="setTrainingGoal()">设定目标</button>
      </div>
      <div id="trainResult" style="margin-top:12px"></div>
    </div>
    <div class="card">
      <div class="card-title">📋 所有训练目标</div>
      <div id="allGoals"></div>
    </div>
    <div class="card">
      <div style="display:flex;gap:8px">
        <button class="btn btn-sm" onclick="triggerWake()">⚡ 触发意识唤醒</button>
        <button class="btn btn-sm btn-outline" onclick="refreshDashboard()">🔄 刷新状态</button>
      </div>
    </div>
  </div>

  <!-- Evolution Log Panel -->
  <div class="panel" id="panel-evolution">
    <div class="card">
      <div class="card-title">🧬 进化决策历史</div>
      <div id="evolutionLog"></div>
    </div>
  </div>

  <!-- Chat Panel -->
  <div class="panel" id="panel-chat">
    <div class="chat-container">
      <div class="chat-messages" id="chatMessages"></div>
      <div class="chat-input-row">
        <input class="chat-input" id="chatInput" placeholder="输入消息..." onkeydown="if(event.key==='Enter')sendChat()">
        <button class="btn" onclick="sendChat()">发送</button>
      </div>
    </div>
  </div>

  <!-- Agent Panel -->
  <div class="panel" id="panel-agent">
    <div class="card">
      <div class="card-title">🤖 Agent 任务执行 (V4.0)</div>
      <p style="font-size:13px;color:var(--text-secondary);margin-bottom:12px">
        使用真正的 Agent 执行任务。AI 将自主选择工具(搜索、代码、浏览器等)来完成任务。
      </p>
      <div style="display:flex;gap:8px">
        <input class="chat-input" id="agentInput" placeholder="例: 搜索最新的AI论文趋势并总结">
        <button class="btn" onclick="runAgentTask()">执行</button>
      </div>
      <div id="agentResult" style="margin-top:16px"></div>
    </div>
    <div class="card">
      <div class="card-title">📊 Agent 统计</div>
      <div id="agentStats"></div>
    </div>
  </div>

  <!-- Tools Panel -->
  <div class="panel" id="panel-tools">
    <div class="card">
      <div class="card-title">🔧 工具列表</div>
      <div id="toolList"></div>
    </div>
  </div>

  <!-- Platforms Panel -->
  <div class="panel" id="panel-platforms">
    <div class="card">
      <div class="card-title">🌐 通信平台状态 (14个平台)</div>
      <div style="display:flex;gap:8px;margin-bottom:12px;flex-wrap:wrap">
        <button class="btn btn-sm" onclick="startPlatformGateway()">启动平台网关</button>
        <button class="btn btn-sm btn-outline" onclick="stopPlatformGateway()">停止平台网关</button>
        <button class="btn btn-sm btn-outline" onclick="loadPlatforms()">刷新平台状态</button>
      </div>
      <div id="platformRuntime" style="font-size:12px;color:var(--text-secondary);margin-bottom:12px"></div>
      <div class="card-grid" id="platformGrid"></div>
    </div>
    <div class="card">
      <div class="card-title">🔐 部署激活</div>
      <div style="font-size:12px;color:var(--text-secondary);line-height:1.7;margin-bottom:12px">
        用户可在此录入真实模型与平台凭据。系统会本地写入运行配置、同步 Hermes 运行时，并在当前管理台内刷新 AI 配置。
        留空字段不会覆盖现有值。
      </div>
      <div class="card-grid">
        <div class="goal-item">
          <div class="goal-title">Model Providers</div>
          <div style="display:grid;gap:8px">
            <input class="chat-input" type="password" id="cred_openai_api_key" placeholder="OPENAI_API_KEY">
            <input class="chat-input" type="password" id="cred_anthropic_api_key" placeholder="ANTHROPIC_API_KEY">
            <input class="chat-input" type="password" id="cred_groq_api_key" placeholder="GROQ_API_KEY">
            <input class="chat-input" type="password" id="cred_together_api_key" placeholder="TOGETHER_API_KEY">
            <input class="chat-input" type="password" id="cred_deepseek_api_key" placeholder="DEEPSEEK_API_KEY">
            <input class="chat-input" type="password" id="cred_moonshot_api_key" placeholder="MOONSHOT_API_KEY">
          </div>
        </div>
        <div class="goal-item">
          <div class="goal-title">Telegram</div>
          <div style="display:grid;gap:8px">
            <input class="chat-input" type="password" id="cred_telegram_bot_token" placeholder="TELEGRAM_BOT_TOKEN">
            <input class="chat-input" type="text" id="cred_telegram_home_channel" placeholder="TELEGRAM_HOME_CHANNEL">
            <input class="chat-input" type="text" id="cred_telegram_allowed_users" placeholder="TELEGRAM_ALLOWED_USERS">
          </div>
        </div>
        <div class="goal-item">
          <div class="goal-title">Discord</div>
          <div style="display:grid;gap:8px">
            <input class="chat-input" type="password" id="cred_discord_bot_token" placeholder="DISCORD_BOT_TOKEN">
            <input class="chat-input" type="text" id="cred_discord_home_channel" placeholder="DISCORD_HOME_CHANNEL">
            <input class="chat-input" type="text" id="cred_discord_allowed_users" placeholder="DISCORD_ALLOWED_USERS">
          </div>
        </div>
        <div class="goal-item">
          <div class="goal-title">Slack</div>
          <div style="display:grid;gap:8px">
            <input class="chat-input" type="password" id="cred_slack_bot_token" placeholder="SLACK_BOT_TOKEN">
            <input class="chat-input" type="password" id="cred_slack_app_token" placeholder="SLACK_APP_TOKEN">
            <input class="chat-input" type="text" id="cred_slack_home_channel" placeholder="SLACK_HOME_CHANNEL">
            <input class="chat-input" type="text" id="cred_slack_allowed_users" placeholder="SLACK_ALLOWED_USERS">
          </div>
        </div>
      </div>
      <div style="display:flex;gap:8px;margin:16px 0 12px;flex-wrap:wrap">
        <button class="btn btn-sm" onclick="activateDeployment()">保存并激活</button>
        <button class="btn btn-sm btn-outline" onclick="loadDeploymentStatus()">刷新激活状态</button>
      </div>
      <div id="platformActivationStatus" style="font-size:12px;color:var(--text-secondary);margin-bottom:12px"></div>
      <div class="card-grid" id="credentialStatusGrid"></div>
    </div>
  </div>

</main>

<script>
const API = '';
const ACTIVATION_FIELDS = [
  'OPENAI_API_KEY', 'ANTHROPIC_API_KEY', 'GROQ_API_KEY', 'TOGETHER_API_KEY', 'DEEPSEEK_API_KEY', 'MOONSHOT_API_KEY',
  'TELEGRAM_BOT_TOKEN', 'TELEGRAM_HOME_CHANNEL', 'TELEGRAM_ALLOWED_USERS',
  'DISCORD_BOT_TOKEN', 'DISCORD_HOME_CHANNEL', 'DISCORD_ALLOWED_USERS',
  'SLACK_BOT_TOKEN', 'SLACK_APP_TOKEN', 'SLACK_HOME_CHANNEL', 'SLACK_ALLOWED_USERS'
];

function switchTab(name) {
  document.querySelectorAll('.tab').forEach((t, i) => {
    const panels = ['dashboard','training','evolution','chat','agent','tools','platforms'];
    t.classList.toggle('active', panels[i] === name);
  });
  document.querySelectorAll('.panel').forEach(p => p.classList.remove('active'));
  document.getElementById('panel-' + name).classList.add('active');
}

async function fetchJSON(url, opts) {
  try {
    const r = await fetch(API + url, opts);
    return await r.json();
  } catch(e) {
    console.error(e);
    return null;
  }
}

// --- Dashboard ---
async function refreshDashboard() {
  const d = await fetchJSON('/api/dashboard');
  if(!d) return;

  // Status indicator
  const dot = document.getElementById('statusDot');
  const txt = document.getElementById('statusText');
  dot.className = 'status-dot ' + (d.state === 'active' ? 'active' : d.state === 'error' ? 'error' : 'dormant');
  txt.textContent = d.state;

  // Stats
  const stats = document.getElementById('dashboardStats');
  stats.innerHTML = `
    <div class="stat-box"><div class="stat-value">${d.wake_count}</div><div class="stat-label">唤醒次数</div></div>
    <div class="stat-box"><div class="stat-value">${d.total_learning_sessions}</div><div class="stat-label">学习会话</div></div>
    <div class="stat-box"><div class="stat-value">${d.total_evolution_cycles}</div><div class="stat-label">进化周期</div></div>
    <div class="stat-box"><div class="stat-value">$${(d.daily_budget_remaining||0).toFixed(2)}</div><div class="stat-label">日预算剩余</div></div>
  `;

  // Radar chart
  drawRadar(d.capability_radar);

  // Active goals
  const goalsDiv = document.getElementById('activeGoals');
  const goals = d.training_goals || {};
  const goalEntries = Object.entries(goals).filter(([,g]) => !g.completed);
  if(goalEntries.length > 0) {
    goalsDiv.innerHTML = goalEntries.map(([id, g]) => `
      <div class="goal-item">
        <div class="goal-title">${g.description}</div>
        <div style="font-size:12px;color:var(--text-muted)">领域: ${g.target_domains.join(', ')} | 目标: ${g.target_score}</div>
        <div class="goal-progress"><div class="goal-progress-bar" style="width:${g.progress}%"></div></div>
        <div style="font-size:11px;color:var(--text-muted);margin-top:4px">${g.progress}% 完成</div>
      </div>
    `).join('');
  } else {
    goalsDiv.innerHTML = '<p style="color:var(--text-muted)">暂无活跃训练目标</p>';
  }

  // Recent decisions
  const decsDiv = document.getElementById('recentDecisions');
  const decs = d.recent_decisions || [];
  if(decs.length > 0) {
    decsDiv.innerHTML = decs.map(dec => `
      <div class="evo-item">
        <span class="evo-icon">${dec.executed ? '✅' : '⏳'}</span>
        <div>
          <span class="evo-domain">${dec.domain}</span>: ${dec.action}
          <span style="color:var(--text-muted);font-size:11px">| 信心: ${(dec.confidence*100).toFixed(0)}%</span>
        </div>
      </div>
    `).join('');
  }

  // All goals (for training panel)
  const allGoalsDiv = document.getElementById('allGoals');
  if(Object.keys(goals).length > 0) {
    allGoalsDiv.innerHTML = Object.entries(goals).map(([id, g]) => `
      <div class="goal-item">
        <div class="goal-title">${g.completed ? '✅' : '🎯'} ${g.description}</div>
        <div style="font-size:12px;color:var(--text-muted)">${g.target_domains.join(', ')} | Score: ${g.target_score}</div>
        <div class="goal-progress"><div class="goal-progress-bar" style="width:${g.progress}%"></div></div>
        <div style="font-size:11px;margin-top:4px">${g.progress}% | Path: ${(g.learning_path||[]).length} steps</div>
      </div>
    `).join('');
  }

  // Evolution log
  const evoDiv = document.getElementById('evolutionLog');
  if(decs.length > 0) {
    evoDiv.innerHTML = decs.map(dec => `
      <div class="evo-item">
        <span class="evo-icon">${dec.executed ? '✅' : '❌'}</span>
        <div>
          <span class="evo-domain">[${dec.domain}]</span> ${dec.action}
          <div style="font-size:11px;color:var(--text-muted)">
            信心: ${(dec.confidence*100).toFixed(0)}%
            ${dec.result ? ' | 结果: ' + dec.result : ''}
          </div>
        </div>
      </div>
    `).join('');
  } else {
    evoDiv.innerHTML = '<p style="color:var(--text-muted)">暂无进化记录</p>';
  }

  renderAgentStats(d);
}

function renderAgentStats(d) {
  const agent = d.agent_stats || {};
  const runtime = d.runtime || {};
  const gateway = d.gateway || {};
  const target = document.getElementById('agentStats');
  if(!target) return;

  const successRate = ((agent.success_rate || 0) * 100).toFixed(0);
  const topTools = (agent.top_tools || []).slice(0, 5).map(([name, count]) => `${name} (${count})`).join(', ') || 'none';
  const missingDeps = (gateway.missing_dependencies || []).join(', ') || 'none';

  target.innerHTML = `
    <div class="stat-row">
      <div class="stat-box"><div class="stat-value">${agent.total_tasks || 0}</div><div class="stat-label">Agent tasks</div></div>
      <div class="stat-box"><div class="stat-value">${successRate}%</div><div class="stat-label">Success rate</div></div>
      <div class="stat-box"><div class="stat-value">${runtime.autonomy_mode || 'governed'}</div><div class="stat-label">Autonomy mode</div></div>
    </div>
    <div class="goal-item">
      <div class="goal-title">Hermes runtime</div>
      <div style="font-size:12px;color:var(--text-muted);line-height:1.7">
        Source: ${escapeHtml(runtime.source || 'unknown')}<br>
        Root: ${escapeHtml(runtime.root || 'not found')}<br>
        Home: ${escapeHtml(runtime.home || 'not set')}<br>
        Missing gateway deps: ${escapeHtml(missingDeps)}<br>
        Top tools: ${escapeHtml(topTools)}
      </div>
    </div>
  `;
}

// --- Radar Chart ---
function drawRadar(profile) {
  const canvas = document.getElementById('radarCanvas');
  if(!canvas || !profile) return;
  const ctx = canvas.getContext('2d');
  const W = canvas.width, H = canvas.height;
  const cx = W/2, cy = H/2, R = Math.min(W,H)/2 - 40;

  ctx.clearRect(0,0,W,H);

  const scores = profile.scores || {};
  const labels = Object.keys(scores);
  const values = Object.values(scores);
  const n = labels.length;
  if(n < 3) return;

  const angleStep = (2 * Math.PI) / n;

  // Grid rings
  for(let ring = 1; ring <= 5; ring++) {
    const r = R * ring / 5;
    ctx.beginPath();
    for(let i = 0; i <= n; i++) {
      const a = i * angleStep - Math.PI/2;
      const x = cx + r * Math.cos(a);
      const y = cy + r * Math.sin(a);
      i === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y);
    }
    ctx.strokeStyle = 'rgba(255,255,255,' + (ring === 5 ? 0.12 : 0.05) + ')';
    ctx.stroke();
  }

  // Spokes
  for(let i = 0; i < n; i++) {
    const a = i * angleStep - Math.PI/2;
    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.lineTo(cx + R * Math.cos(a), cy + R * Math.sin(a));
    ctx.strokeStyle = 'rgba(255,255,255,0.06)';
    ctx.stroke();
  }

  // Data polygon
  ctx.beginPath();
  for(let i = 0; i <= n; i++) {
    const idx = i % n;
    const v = (values[idx] || 0) / 10;
    const a = idx * angleStep - Math.PI/2;
    const x = cx + R * v * Math.cos(a);
    const y = cy + R * v * Math.sin(a);
    i === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y);
  }
  ctx.fillStyle = 'rgba(139, 92, 246, 0.2)';
  ctx.fill();
  ctx.strokeStyle = '#8b5cf6';
  ctx.lineWidth = 2;
  ctx.stroke();

  // Data points + labels
  ctx.fillStyle = '#e2e8f0';
  ctx.font = '11px Inter, sans-serif';
  ctx.textAlign = 'center';
  for(let i = 0; i < n; i++) {
    const v = (values[i] || 0) / 10;
    const a = i * angleStep - Math.PI/2;

    // Point
    const px = cx + R * v * Math.cos(a);
    const py = cy + R * v * Math.sin(a);
    ctx.beginPath();
    ctx.arc(px, py, 4, 0, 2*Math.PI);
    ctx.fillStyle = '#8b5cf6';
    ctx.fill();

    // Label
    const lx = cx + (R + 22) * Math.cos(a);
    const ly = cy + (R + 22) * Math.sin(a);
    ctx.fillStyle = '#94a3b8';
    ctx.fillText(labels[i].replace('_',' '), lx, ly + 4);
  }

  // Center score
  const avg = profile.average || 0;
  ctx.fillStyle = '#e2e8f0';
  ctx.font = 'bold 20px Inter';
  ctx.textAlign = 'center';
  ctx.fillText(avg.toFixed(1), cx, cy + 7);
}

// --- Set Training Goal ---
async function setTrainingGoal() {
  const input = document.getElementById('trainInput');
  const desc = input.value.trim();
  if(!desc) return;

  const resultDiv = document.getElementById('trainResult');
  resultDiv.innerHTML = '<p style="color:var(--accent-cyan)">⏳ 分析训练意图...</p>';

  const data = await fetchJSON('/api/train', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({description: desc})
  });

  if(data) {
    resultDiv.innerHTML = `
      <div class="goal-item">
        <div class="goal-title">✅ ${data.message || '目标已设定'}</div>
        <div style="font-size:12px;color:var(--text-muted)">
          Goal ID: ${data.goal_id || 'N/A'}<br>
          Domains: ${(data.intent?.domains || []).join(', ')}<br>
          Target Score: ${data.intent?.target_score || 'N/A'}
        </div>
      </div>`;
    input.value = '';
    setTimeout(refreshDashboard, 500);
  }
}

// --- Trigger Wake ---
async function triggerWake() {
  await fetchJSON('/api/wake', {method: 'POST'});
  setTimeout(refreshDashboard, 2000);
}

// --- Chat ---
async function sendChat() {
  const input = document.getElementById('chatInput');
  const msg = input.value.trim();
  if(!msg) return;

  const msgs = document.getElementById('chatMessages');
  msgs.innerHTML += `<div class="msg msg-user">${escapeHtml(msg)}</div>`;
  input.value = '';
  msgs.scrollTop = msgs.scrollHeight;

  const data = await fetchJSON('/api/chat', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({message: msg})
  });

  if(data && data.reply) {
    msgs.innerHTML += `<div class="msg msg-ai">${escapeHtml(data.reply)}</div>`;
  } else {
    msgs.innerHTML += `<div class="msg msg-ai" style="color:var(--accent-rose)">⚠️ 未获取到响应</div>`;
  }
  msgs.scrollTop = msgs.scrollHeight;
}

// --- Agent Task ---
async function runAgentTask() {
  const input = document.getElementById('agentInput');
  const task = input.value.trim();
  if(!task) return;

  const resultDiv = document.getElementById('agentResult');
  resultDiv.innerHTML = '<p style="color:var(--accent-cyan)">⏳ Agent 正在执行任务...</p>';

  const data = await fetchJSON('/api/agent/run', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({task: task})
  });

  if(data) {
    resultDiv.innerHTML = `
      <div class="card" style="margin:0">
        <div class="card-title">${data.success ? '✅ 成功' : '❌ 失败'}</div>
        ${data.output_preview ? `<pre style="white-space:pre-wrap;font-size:13px;color:var(--text-secondary);max-height:300px;overflow:auto">${escapeHtml(data.output_preview)}</pre>` : ''}
        <div style="font-size:12px;color:var(--text-muted);margin-top:8px">
          工具: ${(data.tools_used||[]).join(', ') || 'none'} |
          调用: ${data.tool_calls || 0} |
          耗时: ${(data.duration_seconds||0).toFixed(1)}s |
          模型: ${data.model_used || 'N/A'}
        </div>
        ${data.error ? `<div style="color:var(--accent-rose);font-size:12px;margin-top:4px">错误: ${escapeHtml(data.error)}</div>` : ''}
      </div>`;
    input.value = '';
  }
}

// --- Load Tools ---
async function loadTools() {
  const data = await fetchJSON('/api/tools');
  if(!data) return;
  const div = document.getElementById('toolList');
  const tools = data.tools || [];
  div.innerHTML = tools.map(t => `
    <div class="evo-item">
      <span class="evo-icon">🔧</span>
      <div>
        <span class="evo-domain">${t.name}</span>
        <span style="font-size:11px;color:var(--text-muted)"> [${t.category}] [${t.safety_level}]</span>
        <div style="font-size:12px;color:var(--text-secondary)">${(t.description||'').substring(0,100)}</div>
      </div>
    </div>
  `).join('');
}

// --- Load Platforms ---
async function loadPlatforms() {
  const data = await fetchJSON('/api/platforms');
  if(!data) return;
  const grid = document.getElementById('platformGrid');
  const runtime = document.getElementById('platformRuntime');
  const icons = {
    telegram: '📱', discord: '🎮', whatsapp: '📲', slack: '💼',
    signal: '🔒', email: '📧', dingtalk: '🔔', feishu: '🐦',
    wecom: '🏢', matrix: '🔗', mattermost: '💬', sms: '📩',
    homeassistant: '🏠', webhook: '🔌'
  };
  const statusColors = {connected: 'var(--accent-green)', configured: 'var(--accent-amber)', not_configured: 'var(--text-muted)'};
  const platformStatus = data.platform_status || {};
  const webhook = (data.runtime_bootstrap || {}).webhook || {};
  const connected = (data.connected_platforms || []).join(', ') || 'none';

  runtime.innerHTML = `
    <div>Connected: <span style="color:var(--text-primary)">${escapeHtml(connected)}</span></div>
    <div>Webhook: <span style="color:var(--text-primary)">${escapeHtml(webhook.url || 'not provisioned')}</span></div>
    <div>Webhook Secret: <span style="color:var(--text-primary)">${escapeHtml(webhook.secret_masked || 'not set')}</span></div>
    <div>Last Error: <span style="color:var(--text-primary)">${escapeHtml(data.last_start_error || data.init_error || 'none')}</span></div>
  `;

  grid.innerHTML = Object.entries(platformStatus).map(([name, status]) => `
    <div class="platform-item">
      <span class="platform-icon">${icons[name] || '🌐'}</span>
      <span style="flex:1;text-transform:capitalize">${name}</span>
      <span style="color:${statusColors[status]||'var(--text-muted)'};font-size:12px">${status}</span>
    </div>
  `).join('');
}

async function startPlatformGateway() {
  await fetchJSON('/api/platforms/start', {method:'POST'});
  await loadPlatforms();
  await refreshDashboard();
}

async function stopPlatformGateway() {
  await fetchJSON('/api/platforms/stop', {method:'POST'});
  await loadPlatforms();
  await refreshDashboard();
}

async function loadDeploymentStatus() {
  const data = await fetchJSON('/api/deployment/credentials');
  if(!data) return;

  const status = document.getElementById('platformActivationStatus');
  const grid = document.getElementById('credentialStatusGrid');
  const warnings = data.warnings || [];
  const providers = (data.providers_configured || []).join(', ') || 'none';
  const platforms = Object.entries(data.platforms_configured || {})
    .map(([name, ready]) => `${name}:${ready ? 'ready' : 'empty'}`)
    .join(', ');

  status.innerHTML = `
    <div>Project .env: <span style="color:var(--text-primary)">${escapeHtml(data.project_env_path || 'unknown')}</span></div>
    <div>Hermes .env: <span style="color:var(--text-primary)">${escapeHtml(data.hermes_env_path || 'unknown')}</span></div>
    <div>Synthesis Mode: <span style="color:var(--text-primary)">${escapeHtml(data.synthesis_mode || 'unknown')}</span></div>
    <div>Providers: <span style="color:var(--text-primary)">${escapeHtml(providers)}</span></div>
    <div>Platforms: <span style="color:var(--text-primary)">${escapeHtml(platforms || 'none')}</span></div>
    ${warnings.length ? `<div style="color:var(--accent-amber);margin-top:6px">${warnings.map(w => escapeHtml(w)).join('<br>')}</div>` : ''}
  `;

  grid.innerHTML = Object.entries(data.fields || {}).map(([name, meta]) => `
    <div class="platform-item">
      <span style="flex:1">${escapeHtml(meta.label || name)}</span>
      <span style="font-size:12px;color:${meta.configured ? 'var(--accent-green)' : 'var(--text-muted)'}">
        ${meta.configured ? escapeHtml(meta.masked || 'configured') : 'empty'}
      </span>
    </div>
  `).join('');
}

async function activateDeployment() {
  const credentials = {};
  ACTIVATION_FIELDS.forEach(name => {
    const input = document.getElementById(credentialFieldId(name));
    if(!input) return;
    const value = input.value.trim();
    if(value) credentials[name] = value;
  });

  const status = document.getElementById('platformActivationStatus');
  if(Object.keys(credentials).length === 0) {
    status.innerHTML = '<div style="color:var(--accent-amber)">请至少填写一个凭据字段后再执行激活。</div>';
    return;
  }

  status.innerHTML = '<div style="color:var(--accent-cyan)">正在写入凭据并刷新运行时...</div>';
  const data = await fetchJSON('/api/deployment/activate', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({credentials})
  });

  if(!data) {
    status.innerHTML = '<div style="color:var(--accent-rose)">激活失败：未收到有效响应。</div>';
    return;
  }

  ACTIVATION_FIELDS.forEach(name => {
    const input = document.getElementById(credentialFieldId(name));
    if(input) input.value = '';
  });

  await loadDeploymentStatus();
  await loadPlatforms();
  await refreshDashboard();
}

function escapeHtml(s) {
  const d = document.createElement('div');
  d.textContent = s;
  return d.innerHTML;
}

function credentialFieldId(name) {
  return 'cred_' + name.toLowerCase();
}

// --- Init ---
refreshDashboard();
loadTools();
loadPlatforms();
loadDeploymentStatus();
setInterval(refreshDashboard, 30000);
</script>
</body>
</html>
"""


# ========================================================================
# FastAPI 应用
# ========================================================================

def create_app():
    if not FASTAPI_AVAILABLE:
        raise RuntimeError("FastAPI 未安装")

    _sdk = None

    async def close_sdk_instance(sdk):
        if sdk is None:
            return
        try:
            await sdk.aclose()
        except Exception:
            pass

    @asynccontextmanager
    async def lifespan(app):
        nonlocal _sdk
        try:
            yield
        finally:
            await close_sdk_instance(_sdk)
            _sdk = None

    app = FastAPI(title="CQA-Godhead V4.0 Admin Console", lifespan=lifespan)

    # 延迟初始化 SDK

    def get_sdk():
        nonlocal _sdk
        if _sdk is None:
            from interfaces.agent_sdk import GodheadSDK
            _sdk = GodheadSDK()
        return _sdk

    async def recycle_sdk(start_local_gateway: bool = False):
        nonlocal _sdk
        previous_sdk = _sdk
        await close_sdk_instance(previous_sdk)
        _sdk = None
        sdk = get_sdk()
        started = False
        if start_local_gateway:
            try:
                started = await sdk.gateway_bridge.start_gateway()
            except Exception:
                started = False
        return sdk, started

    # --- Pages ---

    @app.get("/", response_class=HTMLResponse)
    async def home():
        return WEB_CONSOLE_HTML

    # --- Dashboard API ---

    @app.get("/api/dashboard")
    async def dashboard():
        sdk = get_sdk()
        return JSONResponse(sdk.get_consciousness_dashboard())

    # --- Training API ---

    class TrainRequest(BaseModel):
        description: str

    @app.post("/api/train")
    async def train(req: TrainRequest):
        sdk = get_sdk()
        result = sdk.analyze_training_content(req.description)
        return JSONResponse(result)

    # --- Wake API ---

    @app.post("/api/wake")
    async def wake():
        sdk = get_sdk()
        sdk.trigger_wake()
        return JSONResponse({"status": "wake triggered"})

    # --- Chat API ---

    class ChatRequest(BaseModel):
        message: str

    @app.post("/api/chat")
    async def chat(req: ChatRequest):
        sdk = get_sdk()
        try:
            result = sdk.synthesize(req.message, budget=1.0)
            reply = result.get("final_answer", str(result))
        except Exception as e:
            reply = f"处理失败: {e}"
        return JSONResponse({"reply": reply})

    # --- Agent API ---

    class AgentRequest(BaseModel):
        task: str

    @app.post("/api/agent/run")
    async def agent_run(req: AgentRequest):
        sdk = get_sdk()
        result = sdk.run_task(req.task)
        return JSONResponse(result)

    # --- Tools API ---

    @app.get("/api/tools")
    async def tools():
        sdk = get_sdk()
        tool_list = sdk.tool_orchestrator.list_tools()
        tools_data = []
        for t in tool_list:
            tools_data.append({
                "name": t.name,
                "description": t.description[:150],
                "category": t.category.value if hasattr(t.category, 'value') else str(t.category),
                "safety_level": t.safety_level.value if hasattr(t.safety_level, 'value') else str(t.safety_level),
            })
        return JSONResponse({"tools": tools_data})

    # --- Platforms API ---

    @app.get("/api/platforms")
    async def platforms():
        sdk = get_sdk()
        return JSONResponse(sdk.gateway_bridge.get_stats())

    @app.post("/api/platforms/start")
    async def platforms_start():
        sdk = get_sdk()
        started = await sdk.gateway_bridge.start_gateway()
        stats = sdk.gateway_bridge.get_stats()
        stats["started"] = started
        return JSONResponse(stats)

    @app.post("/api/platforms/stop")
    async def platforms_stop():
        sdk = get_sdk()
        await sdk.gateway_bridge.stop_gateway()
        stats = sdk.gateway_bridge.get_stats()
        stats["stopped"] = True
        return JSONResponse(stats)

    # --- Deployment Activation API ---

    class DeploymentActivateRequest(BaseModel):
        credentials: dict[str, str] = {}

    @app.get("/api/deployment/credentials")
    async def deployment_credentials():
        from core.deployment_activation import get_activation_status

        return JSONResponse(get_activation_status())

    @app.post("/api/deployment/activate")
    async def deployment_activate(req: DeploymentActivateRequest):
        from core.deployment_activation import apply_activation_updates

        current_sdk = get_sdk()
        gateway_stats = current_sdk.gateway_bridge.get_stats()
        local_gateway_running = bool(getattr(current_sdk.gateway_bridge, "_gateway_runner", None))
        external_gateway_running = (
            (gateway_stats.get("external_runtime_status") or {}).get("gateway_state") == "running"
        )
        platform_keys_updated = any(
            key in req.credentials
            for key in (
                "TELEGRAM_BOT_TOKEN",
                "DISCORD_BOT_TOKEN",
                "SLACK_BOT_TOKEN",
                "SLACK_APP_TOKEN",
                "TELEGRAM_HOME_CHANNEL",
                "DISCORD_HOME_CHANNEL",
                "SLACK_HOME_CHANNEL",
                "TELEGRAM_ALLOWED_USERS",
                "DISCORD_ALLOWED_USERS",
                "SLACK_ALLOWED_USERS",
            )
        )

        result = apply_activation_updates(req.credentials)
        restart_local_gateway = (
            (local_gateway_running or platform_keys_updated)
            and not external_gateway_running
        )
        sdk, started_local_gateway = await recycle_sdk(start_local_gateway=restart_local_gateway)

        result["runtime"] = sdk.get_runtime_status()
        result["gateway"] = sdk.gateway_bridge.get_stats()
        result["external_platform_gateway_running"] = external_gateway_running
        result["local_platform_gateway_restarted"] = started_local_gateway

        warnings = result.setdefault("warnings", [])
        if external_gateway_running and platform_keys_updated:
            warnings.append(
                "An external platform gateway process is running. Restart that process to load the new platform credentials."
            )
        if any(
            key in req.credentials
            for key in (
                "OPENAI_API_KEY",
                "ANTHROPIC_API_KEY",
                "GROQ_API_KEY",
                "TOGETHER_API_KEY",
                "DEEPSEEK_API_KEY",
                "MOONSHOT_API_KEY",
            )
        ):
            warnings.append(
                "The web console runtime has been refreshed. Restart any separately started REST gateway process if it also needs the new model credentials."
            )

        return JSONResponse(result)

    # --- Status API ---

    @app.get("/api/status")
    async def status():
        sdk = get_sdk()
        return JSONResponse(sdk.get_status())

    @app.get("/api/health")
    async def health():
        sdk = get_sdk()
        return JSONResponse({
            "status": "ok",
            "service": "web-console",
            "version": "4.0.0",
            "platforms": sdk.gateway_bridge.get_connected_platforms(),
        })

    return app


# ========================================================================
# 启动
# ========================================================================

def start_web_chat():
    if not FASTAPI_AVAILABLE:
        print("❌ FastAPI 未安装。运行: pip install fastapi uvicorn")
        return

    from core.config import settings

    app = create_app()
    port = settings.web_chat_port

    print(f"""
   ================================================================
   |                                                                |
   |     CQA-Godhead V4.0 — Admin Console                          |
   |     http://localhost:{port}                                     |
   |     Press Ctrl+C to stop                                       |
   |                                                                |
   ================================================================
    """)

    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=port, log_level="info")


if __name__ == "__main__":
    start_web_chat()
