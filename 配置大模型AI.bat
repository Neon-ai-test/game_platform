@echo off
chcp 65001 >nul
title 配置豆包AI（五子棋）

echo.
echo ╔════════════════════════════════════════════════╗
echo ║         五子棋豆包AI配置工具                    ║
echo ║     （字节跳动豆包大模型）                      ║
echo ╚════════════════════════════════════════════════╝
echo.
echo ⚠️  当前版本仅支持豆包AI
echo 💡 其他模型（OpenAI、DeepSeek等）等待后续更新
echo.
pause
cls

echo.
echo ╔════════════════════════════════════════════════╗
echo ║           步骤1：准备工作                       ║
echo ╚════════════════════════════════════════════════╝
echo.
echo 在开始配置前，请确保你已经：
echo.
echo 1. 注册火山方舟账号：https://www.volcengine.com
echo 2. 创建API密钥（ARK_API_KEY）
echo 3. ⚠️  创建推理接入点（不是激活模型！）
echo 4. 复制推理接入点ID（格式：doubao-seed-1-6-xxx-xxxxxx）
echo.
echo ═══════════════════════════════════════════════
echo 💡 提示：
echo    - 推理接入点ID ≠ 模型名称
echo    - 必须在控制台的【推理接入】菜单创建
echo    - 推荐选择 Doubao-lite 系列（快速、低成本）
echo ═══════════════════════════════════════════════
echo.
echo 是否已准备好上述信息？
set /p ready=输入 Y 继续，其他键退出: 

if /i not "%ready%"=="Y" (
    echo.
    echo 请先完成准备工作后再运行此脚本。
    echo 详细说明见：games\gomoku\豆包AI配置说明.md
    pause
    exit /b
)

cls

echo.
echo ╔════════════════════════════════════════════════╗
echo ║           步骤2：输入配置信息                   ║
echo ╚════════════════════════════════════════════════╝
echo.

:input_api_key
set /p API_KEY=请输入你的豆包API密钥: 

if "%API_KEY%"=="" (
    echo ❌ 错误：API密钥不能为空
    echo.
    goto :input_api_key
)

echo.

:input_model_id
set /p MODEL_ID=请输入推理接入点ID（例如：doubao-seed-1-6-lite-251015）: 

if "%MODEL_ID%"=="" (
    echo ❌ 错误：推理接入点ID不能为空
    echo.
    goto :input_model_id
)

:: 检查是否误填了模型名称
echo %MODEL_ID% | findstr /C:"doubao-pro-" /C:"doubao-lite-" /C:"doubao-seed" >nul
if not errorlevel 1 (
    echo.
    echo ⚠️  警告：请确认你填的是推理接入点ID，不是模型名称！
    echo.
    echo ❌ 错误示例：doubao-pro-4k （这是模型名称）
    echo ✅ 正确示例：doubao-seed-1-6-lite-251015 （这是接入点ID）
    echo.
    set /p confirm=确认继续？(Y/N): 
    if /i not "%confirm%"=="Y" goto :input_model_id
)

cls

echo.
echo ╔════════════════════════════════════════════════╗
echo ║           步骤3：保存配置                       ║
echo ╚════════════════════════════════════════════════╝
echo.

:: 豆包API地址（固定）
set BASE_URL=https://ark.cn-beijing.volces.com/api/v3

echo 正在配置...
echo.

:: 设置环境变量（当前会话）
set ARK_API_KEY=%API_KEY%
set ARK_MODEL_ID=%MODEL_ID%

:: 兼容旧版配置
set OPENAI_API_KEY=%API_KEY%
set OPENAI_BASE_URL=%BASE_URL%
set OPENAI_MODEL=%MODEL_ID%

:: 设置永久环境变量
echo 是否设置为永久环境变量？
echo （推荐，这样每次启动游戏都会自动加载配置）
echo.
set /p permanent=输入 Y 设置永久，其他键跳过: 

if /i "%permanent%"=="Y" (
    echo.
    echo 正在设置永久环境变量...
    setx ARK_API_KEY "%API_KEY%" >nul 2>&1
    setx ARK_MODEL_ID "%MODEL_ID%" >nul 2>&1
    
    :: 兼容旧版
    setx OPENAI_API_KEY "%API_KEY%" >nul 2>&1
    setx OPENAI_BASE_URL "%BASE_URL%" >nul 2>&1
    setx OPENAI_MODEL "%MODEL_ID%" >nul 2>&1
    
    if errorlevel 1 (
        echo ⚠  设置永久变量失败，可能需要管理员权限
        echo    当前配置仅在本次会话有效
    ) else (
        echo ✓ 永久环境变量设置成功！
        echo    重启应用后生效
    )
) else (
    echo ℹ  配置仅在本次会话有效
)

cls

echo.
echo ╔════════════════════════════════════════════════╗
echo ║           ✓ 配置完成！                          ║
echo ╚════════════════════════════════════════════════╝
echo.
echo ═══════════════════════════════════════════════
echo   豆包AI配置信息
echo ═══════════════════════════════════════════════
echo.
echo 服务商: 豆包（字节跳动）
echo API地址: %BASE_URL%
echo 推理接入点ID: %MODEL_ID%
echo API密钥: %API_KEY:~0,10%***
echo.
echo ═══════════════════════════════════════════════
echo   下一步
echo ═══════════════════════════════════════════════
echo.
echo 1. 启动游戏平台（双击 启动游戏平台.bat）
echo 2. 进入五子棋游戏
echo 3. 点击【AI设置】按钮
echo 4. 选择【豆包AI】
echo 5. 开始对战！
echo.
echo 💡 提示：也可以在游戏内直接配置，更加方便
echo.
echo ═══════════════════════════════════════════════
echo.

pause
