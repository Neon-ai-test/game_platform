# 五子棋豆包AI配置指南

⚠️ **当前版本仅支持豆包AI（字节跳动），其他模型等待后续版本更新**

## 概述

五子棋游戏支持两种AI模式：
1. **简单AI**：基于规则的本地AI，无需配置
2. **豆包AI**：字节跳动豆包大模型，需要API密钥和推理接入点

## 🚀 快速开始

### 方法1：游戏内配置（推荐）

1. 启动游戏，进入五子棋
2. 点击【AI设置】按钮
3. 选择【豆包AI】
4. 填入API密钥和推理接入点ID
5. 点击【保存并应用】

**详细说明**: 请查看 `豆包AI配置说明.md`

### 方法2：手动编辑配置文件

编辑 `games/gomoku/ai_config.py`：

```python
AI_CONFIG = {
    'mode': 'llm',  # 改为 'llm' 启用豆包AI
    
    'openai': {
        'api_key': 'your-ark-api-key-here',  # 你的豆包API密钥
        'base_url': 'https://ark.cn-beijing.volces.com/api/v3',  # 豆包固定地址
        'model': 'ep-xxxx-xxxx-lite-xxxx',  # 你的推理接入点ID
    }
}
```

### 方法3：使用环境变量（推荐）

**Windows**:
```cmd
setx ARK_API_KEY "your-ark-api-key-here"
setx ARK_MODEL_ID "ep-xxxx-xxxx-lite-xxxx"
```

**Linux/Mac**:
```bash
export ARK_API_KEY="your-ark-api-key-here"
export ARK_MODEL_ID="ep-xxxx-xxxx-lite-xxxx"
```

## ⚠️ 重要：推理接入点 vs 模型名称

### 什么是推理接入点？

豆包使用**推理接入点ID**作为模型标识，格式示例：
- `ep-xxxx-xxxx-lite-xxxx`
- `ep-xxxx-xxxx-pro-xxxx`

### 如何获取？

1. 登录火山方舟控制台：https://console.volcengine.com/ark
2. 进入【推理接入】菜单
3. 点击【创建推理接入点】
4. 选择模型（推荐 Doubao-lite 或 Doubao-pro）
5. 复制接入点ID

### 常见错误

❌ **错误**：填写模型名称（如 `doubao-pro-4k`）  
✅ **正确**：填写推理接入点ID（如 `ep-xxxx-xxxx-lite-xxxx`）

## 配置参数说明

### AI_CONFIG参数

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `mode` | AI模式：'simple' 或 'llm' | 'simple' |
| `fallback_to_simple` | API失败时回退到简单AI | True |

### 豆包API配置

| 参数 | 说明 | 示例值 |
|------|------|--------|
| `api_key` | 豆包API密钥（必需） | ARK_API_KEY |
| `base_url` | 豆包API地址（固定） | https://ark.cn-beijing.volces.com/api/v3 |
| `model` | 推理接入点ID（必需） | ep-xxxx-xxxx-lite-xxxx |
| `timeout` | 超时时间（秒） | 15 |
| `max_tokens` | 最大返回tokens | 500 |
| `temperature` | 随机性（0-2） | 0.7 |

## 游戏操作

| 按键/操作 | 功能 |
|----------|------|
| **AI设置按钮** | 打开AI配置菜单 |
| **鼠标点击** | 落子 |
| **重新开始按钮** | 重新开始游戏 |
| **悔棋按钮** | 撤销上一步 |
| **ESC** | 返回菜单 |

## 常见问题

### Q: 如何知道豆包AI是否启用成功？

A: 游戏启动时，控制台会显示：
```
✓ 豆包AI已启用 (接入点ID: ep-xxxx-xxxx-****-xxxx)
```

### Q: 提示 "ModelNotOpen" 怎么办？

A: 这说明您填的不是推理接入点ID。请：
1. 登录火山方舟控制台
2. 进入【推理接入】
3. 创建推理接入点
4. 复制接入点ID（不是模型名称）

详细解决方法见 `豆包AI配置说明.md`

### Q: API调用失败怎么办？

A: 如果启用了 `fallback_to_simple`（默认），会自动切换到简单AI。
控制台会显示：
```
⚠ 豆包AI调用失败: [错误信息]
```

### Q: 豆包AI响应慢怎么办？

A: 可以调整以下参数：
- 减少 `max_tokens`（如300）
- 增加 `timeout`（如15秒）
- 选择更快的推理接入点（如 Doubao-lite 系列）

### Q: 如何降低API成本？

A: 建议：
1. 选择 Doubao-lite 系列（成本低、速度快）
2. 减少 `max_tokens`
3. 只在对战时使用豆包AI

### Q: 后续会支持其他模型吗？

A: 是的！后续版本将逐步支持：
- OpenAI (GPT-3.5, GPT-4)
- DeepSeek
- Moonshot AI (Kimi)
- 其他OpenAI兼容服务

## 安全建议

1. **不要**将API密钥提交到Git仓库
2. **推荐**使用环境变量存储密钥
3. **建议**设置合理的 `timeout` 和 `max_tokens` 限制成本
4. **考虑**使用子账号或限制额度的API密钥

## 调试信息

控制台会显示详细的调试信息：

```
✓ 豆包AI已启用 (接入点ID: ep-xxxx-****-****-xxxx)
🤖 豆包AI落子: (7, 8)
⚠ 豆包AI调用失败: [错误详情]
AI模式已切换为: simple
```

## 技术支持

如果遇到问题，请检查：
1. API密钥是否正确
2. 推理接入点ID是否正确（不是模型名称）
3. 网络连接是否正常
4. 豆包API账户是否有余额
5. `openai` 库版本是否 >= 1.0.0

## 相关文档

- `豆包AI配置说明.md` - 详细配置步骤
- `豆包快速配置.txt` - 快速参考卡片
- `大模型AI使用说明.md` - 功能概述
- `ai_config.py` - 配置文件

---

更新时间: 2025-11-08  
版本: 2.0.0 - 仅支持豆包AI
