# 五子棋大模型AI功能说明

⚠️ **当前版本仅支持豆包AI（字节跳动），其他模型等待后续版本更新**

## 🎯 功能概述

五子棋游戏现已支持接入豆包大模型AI，让你体验更智能的对手！

### 两种AI模式

| 模式 | 说明 | 优势 | 劣势 |
|------|------|------|------|
| **简单AI** | 基于规则的本地AI | 免费、快速、无需配置 | 策略相对简单 |
| **豆包AI** | 字节跳动豆包大模型 | 更智能、更有挑战性 | 需要API密钥、有调用成本 |

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install openai
```

或双击项目根目录的 `安装依赖.bat`

### 2. 配置豆包AI

**⚠️ 重要：必须先创建推理接入点！**

**方法A：游戏内配置（推荐）**

1. 启动游戏，进入五子棋
2. 点击【AI设置】按钮
3. 选择【豆包AI】
4. 填入API密钥和推理接入点ID
5. 点击【保存并应用】

**详细配置说明**：请查看 `豆包AI配置说明.md`

**方法B：手动配置**

编辑 `games/gomoku/ai_config.py`：

```python
AI_CONFIG = {
    'mode': 'llm',
    'openai': {
        'api_key': 'your-ark-api-key-here',  # 你的豆包API密钥
        'base_url': 'https://ark.cn-beijing.volces.com/api/v3',
        'model': 'ep-xxxx-xxxx-lite-xxxx',  # 你的推理接入点ID
    }
}
```

### 3. 开始游戏

运行游戏，AI将自动使用豆包模型！

## 💡 当前支持的服务

### ✅ 豆包（字节跳动）- 唯一支持
- **获取**: https://www.volcengine.com/products/ark
- **特点**: 国产大模型，推理能力强
- **⚠️ 重要**: 必须创建推理接入点，填入接入点ID（不是模型名称）
- **详细配置**: 见 `豆包AI配置说明.md` （必读！）

### 🔜 计划支持（后续版本）
- **OpenAI**: GPT-3.5-turbo, GPT-4
- **DeepSeek**: deepseek-chat（价格低，性能优秀）
- **Moonshot AI (Kimi)**: moonshot-v1-8k
- **其他OpenAI兼容服务**

💡 **提示**: 后续版本将逐步开放更多模型接入

## 🎮 游戏操作

| 按键 | 功能 |
|------|------|
| **T** | 切换AI模式 |
| **鼠标** | 落子 |
| **R** | 重新开始 |
| **U** | 悔棋 |
| **ESC** | 返回菜单 |

## 📊 AI模式显示

游戏界面右侧会显示当前AI模式：

- 🟢 **"AI: 大模型AI"** (绿色) - 正在使用大模型
- ⚪ **"AI: 简单AI"** (灰色) - 正在使用简单AI

## 🔧 高级配置

### 调整AI参数

编辑 `ai_config.py` 中的参数：

```python
'openai': {
    'timeout': 10,           # 超时时间（秒）
    'max_tokens': 500,      # 最大返回tokens
    'temperature': 0.7,     # 随机性（0-2）
}
```

### 备用方案

默认启用自动备用：API调用失败时自动切换到简单AI

```python
'fallback_to_simple': True  # 关闭则失败时不落子
```

## 💰 成本说明

### OpenAI价格（2024参考）
- GPT-3.5-turbo: $0.0015/1K tokens
- 每步约100-300 tokens
- 一局游戏（约30步）: $0.005-0.015

### DeepSeek价格（推荐）
- deepseek-chat: ¥0.001/1K tokens
- **约为OpenAI价格的1/10**
- 一局游戏: ¥0.003-0.009

💡 **省钱建议**: 使用DeepSeek，性能优秀且价格便宜！

## ❓ 常见问题

### Q: 为什么大模型AI不可用？

A: 检查以下几点：
1. 是否安装了 `openai` 库？
2. 是否配置了API密钥？
3. API密钥是否有余额？
4. 网络连接是否正常？

查看控制台输出的详细错误信息。

### Q: 大模型响应太慢怎么办？

A: 可以：
1. 使用DeepSeek（响应更快）
2. 减少 `max_tokens`
3. 增加 `timeout`

### Q: 可以本地运行大模型吗？

A: 可以！只要提供OpenAI兼容API即可。
例如使用Ollama + LiteLLM：

```python
AI_CONFIG['openai']['base_url'] = 'http://localhost:11434/v1'
AI_CONFIG['openai']['model'] = 'llama2'
```

### Q: API调用失败会怎样？

A: 如果启用了备用方案（默认），会自动切换到简单AI继续游戏。

### Q: 如何切换回简单AI？

A: 按 **T** 键即可在两种模式间切换。

## 📚 详细文档

- **配置指南**: `AI_CONFIG_GUIDE.md`
- **快速配置**: `快速配置示例.txt`
- **代码文档**: `ai_player.py`, `ai_config.py`

## 🛡️ 安全提示

1. ⚠️ **不要**将API密钥提交到Git
2. ✅ **推荐**使用环境变量存储密钥
3. ✅ **建议**设置合理的超时和token限制
4. ✅ **考虑**使用子账号或限额API密钥

## 🎉 开始体验

现在就配置你的API密钥，体验更智能的五子棋AI吧！

```bash
# 1. 安装依赖
pip install openai

# 2. 配置（使用配置脚本）
双击 "配置大模型AI.bat"

# 3. 运行游戏
python main.py

# 4. 游戏中按T键切换AI模式
```

---

**版本**: 1.0.0  
**更新**: 2025-11-08  
**技术栈**: OpenAI SDK, Python 3.8+

