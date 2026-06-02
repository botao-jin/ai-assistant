# AI 智能助手 🤖

一个基于 DeepSeek 大模型的 Streamlit AI 聊天助手，支持自定义角色、会话管理和文件上传分析。

## ✨ 功能特性

- 💬 **流式对话** — 实时输出，体验流畅
- 🗂️ **会话管理** — 自动保存/加载/删除历史对话
- 📄 **文件上传** — 支持 txt、pdf、csv、py、md 等格式，AI 可直接分析文件内容
- 🎭 **自定义角色** — 设置 AI 助手昵称和性格，打造专属伴侣
- 🧠 **DeepSeek 驱动** — 使用 DeepSeek Chat 模型

## 🚀 快速开始

### 本地运行

1. 克隆仓库
```bash
git clone https://github.com/botao-jin/ai-assistant.git
cd ai-assistant
```

2. 安装依赖
```bash
pip install -r requirements.txt
```

3. 配置 API Key  
在项目根目录创建 `.streamlit/secrets.toml`：
```toml
DEEPSEEK_API_KEY = "你的DeepSeek API Key"
```

4. 运行
```bash
streamlit run app.py
```

## ☁️ Streamlit Cloud 部署

1. 将代码推送到 GitHub
2. 前往 [share.streamlit.io](https://share.streamlit.io) 连接仓库
3. 在 App Settings → Secrets 中添加：
```toml
DEEPSEEK_API_KEY = "你的DeepSeek API Key"
```

## 📁 项目结构

```
├── app.py              # 主程序
├── requirements.txt    # 依赖列表
├── resources/
│   └── ai.jpg          # Logo 图片
└── sessions/           # 会话存储（本地，已 gitignore）
```

## 🔑 获取 API Key

前往 [DeepSeek 开放平台](https://platform.deepseek.com) 注册并获取 API Key。
