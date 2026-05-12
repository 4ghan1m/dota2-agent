# Dota2 AI 补刀分析 Agent

基于 Streamlit 和 DeepSeek AI 的 Dota2 对线期补刀分析工具。输入比赛 ID 和英雄名称，AI 教练将分析你的补刀表现并提供专业改进建议。

## 功能

- 从 OpenDota API 获取公开比赛数据
- 分析正补、反补、每分钟补刀 (CS/min) 等关键指标
- DeepSeek AI 生成个性化教练建议
- 支持 KDA、GPM、XPM 等全面数据展示

## 安装与运行

1. 克隆仓库
   ```bash
   git clone https://github.com/YOUR_USERNAME/dota2-agent.git
   cd dota2-agent
   ```

2. 创建虚拟环境
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   # 或
   venv\Scripts\activate     # Windows
   ```

3. 安装依赖
   ```bash
   pip install -r requirements.txt
   ```

4. 配置环境变量

   创建 `.env` 文件，填入你的 DeepSeek API Key：
   ```
   DEEPSEEK_API_KEY=your_api_key_here
   ```

5. 启动应用
   ```bash
   streamlit run app.py
   ```

## 使用方法

1. 在 Dota2 客户端查看你的比赛 ID
2. 在应用界面输入比赛 ID 和你的英雄英文名（如 `anti-mage`）
3. 点击"开始分析"，获取 AI 教练的补刀建议

## 技术栈

- **前端**: Streamlit
- **AI**: DeepSeek API (OpenAI 兼容接口)
- **数据**: OpenDota API
- **语言**: Python 3.x

## 依赖

- streamlit >= 1.28.0
- requests >= 2.31.0
- openai >= 1.3.0
- python-dotenv >= 1.0.0

## 注意事项

- 比赛需为公开比赛数据才能通过 OpenDota API 获取
- 需要有效的 DeepSeek API Key
