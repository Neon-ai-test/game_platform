@echo off
chcp 65001 >nul
title 安装游戏平台依赖

echo ========================================
echo 游戏平台 - 依赖安装
echo ========================================
echo.

REM 检查Python
python --version
if %errorlevel% neq 0 (
    echo [错误] 未检测到Python！
    echo 请先安装Python 3.8或更高版本
    echo 下载地址: https://www.python.org/downloads/
    echo.
    pause
    exit /b 1
)

echo.
echo [1/2] 升级pip...
python -m pip install --upgrade pip

echo.
echo [2/3] 安装pygame-ce...
pip install pygame-ce==2.5.6

echo.
echo [3/3] 安装openai (大模型AI支持)...
pip install "openai>=1.0.0"

echo.
if %errorlevel% equ 0 (
    echo ========================================
    echo [✓] 依赖安装成功！
    echo ========================================
    echo.
    echo 现在可以运行"启动游戏平台.bat"来启动程序
) else (
    echo ========================================
    echo [✗] 安装失败！
    echo ========================================
    echo.
    echo 请检查网络连接或手动安装：
    echo pip install pygame-ce==2.5.6 openai
)

echo.
pause

