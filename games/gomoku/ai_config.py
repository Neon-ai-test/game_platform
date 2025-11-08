"""
五子棋AI配置

使用豆包（字节跳动）大模型AI
通过OpenAI SDK接入豆包推理接入点

⚠️ 重要提示：
1. 仅支持豆包AI（其他模型等待后续更新）
2. 必须填写推理接入点ID，不是模型名称
3. 推理接入点ID格式示例：doubao-seed-1-6-lite-251015
"""

import os
from typing import Optional

# AI配置
AI_CONFIG = {
    # AI模式：'simple'(简单AI) 或 'llm'(豆包AI)
    'mode': 'simple',
    
    # 豆包API配置（使用OpenAI SDK）
    'openai': {
        # API Key（必需）
        # 可以在这里直接设置，或使用环境变量 ARK_API_KEY
        'api_key': os.getenv('ARK_API_KEY', ''),
        
        # API Base URL（固定为豆包）
        'base_url': 'https://ark.cn-beijing.volces.com/api/v3',
        
        # 推理接入点ID（必需，不是模型名称！）
        # 示例: doubao-seed-1-6-lite-251015
        # 获取方式：登录火山方舟控制台 -> 推理接入 -> 创建接入点 -> 复制接入点ID
        'model': os.getenv('ARK_MODEL_ID', '您的推理接入点ID'),
        
        # 超时时间（秒）
        'timeout': 20,  # 专业模式允许更长的思考时间
        
        # 最大tokens（专业棋手需要更多思考空间）
        'max_tokens': 300,  # 提升到300，允许更深入的分析
        
        # 温度参数（专业棋手应该是确定性的）
        'temperature': 0.1,  # 保持0.1，确保落子稳定性
        
        # 推理深度（豆包专用参数）
        # 选项: minimal(最快) | low | medium | high(最慢)
        # 专业模式推荐: low或medium，平衡速度和棋力
        'reasoning_effort': 'low',  # 从minimal提升到low，增强棋力
    },
    
    # 备用方案：API调用失败时自动切换到简单AI
    'fallback_to_simple': True,
}


def get_ai_mode() -> str:
    """获取AI模式"""
    return AI_CONFIG['mode']


def set_ai_mode(mode: str):
    """设置AI模式"""
    if mode in ['simple', 'llm']:
        AI_CONFIG['mode'] = mode
        print(f"AI模式已切换为: {mode}")
    else:
        print(f"无效的AI模式: {mode}")


def is_llm_available() -> bool:
    """检查大模型AI是否可用"""
    api_key = AI_CONFIG['openai']['api_key']
    return bool(api_key and api_key.strip())


def get_openai_config() -> dict:
    """获取OpenAI配置"""
    return AI_CONFIG['openai'].copy()


# 豆包配置示例（取消注释使用）
# 注意：推荐通过游戏内设置菜单配置，无需手动编辑此文件

# 方法1：直接设置
# AI_CONFIG['openai']['api_key'] = 'your-ark-api-key-here'  # 你的豆包API密钥
# AI_CONFIG['openai']['model'] = 'ep-xxxx-xxxx-xxxx'  # 你的推理接入点ID

# 方法2：使用环境变量（推荐）
# 设置环境变量：
#   set ARK_API_KEY=你的豆包API密钥
#   set ARK_MODEL_ID=你的推理接入点ID

# 获取豆包API密钥和推理接入点：
# 1. 访问 https://console.volcengine.com/ark
# 2. 创建API密钥（格式示例：xxxx-xxxx-xxxx）
# 3. 创建推理接入点（选择Doubao-lite或Doubao-pro模型）
# 4. 复制接入点ID（格式示例：ep-xxxx-xxxx-xxxx）

# ⚠️ 其他模型（OpenAI、DeepSeek、Moonshot等）等待后续版本更新

