@echo off
chcp 65001 >nul
title 游戏平台

echo ========================================
echo 游戏平台启动器
echo ========================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] 未检测到Python！
    echo 请先安装Python 3.8或更高版本
    echo.
    pause
    exit /b 1
)

echo [✓] Python已安装
echo.

REM 检查pygame-ce是否安装
python -c "import pygame" >nul 2>&1
if %errorlevel% neq 0 (
    echo [警告] 未检测到pygame-ce！
    echo 正在尝试安装...
    echo.
    pip install pygame-ce==2.5.6
    if %errorlevel% neq 0 (
        echo [错误] pygame-ce安装失败！
        echo 请手动运行: pip install pygame-ce==2.5.6
        echo.
        pause
        exit /b 1
    )
    echo [✓] pygame-ce安装成功
    echo.
)

echo [✓] 依赖检查完成
echo.
echo 启动游戏平台...
echo ========================================
echo.

REM 启动游戏平台
python main.py

REM 如果程序异常退出，暂停查看错误
if %errorlevel% neq 0 (
    echo.
    echo ========================================
    echo [错误] 程序异常退出！错误代码: %errorlevel%
    echo ========================================
    pause
)

exit /b %errorlevel%

