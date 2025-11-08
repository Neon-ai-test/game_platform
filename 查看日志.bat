@echo off
chcp 65001 >nul
title 游戏平台 - 查看系统信息

echo ========================================
echo 游戏平台 - 系统信息
echo ========================================
echo.

echo [Python 信息]
python --version
echo.

echo [pygame 信息]
python -c "import pygame; print(f'pygame-ce {pygame.version.ver}')" 2>nul
if %errorlevel% neq 0 (
    echo pygame-ce: 未安装
)
echo.

echo [数据库状态]
if exist "data\platform.db" (
    echo 数据库: 已创建
    for %%A in (data\platform.db) do echo 大小: %%~zA 字节
) else (
    echo 数据库: 未创建
)
echo.

echo [游戏列表]
if exist "games\" (
    dir /b /ad games 2>nul | findstr /v "^__pycache__$"
    if %errorlevel% neq 0 (
        echo (无游戏)
    )
) else (
    echo games目录不存在
)
echo.

echo [项目文件]
echo 主程序: 
if exist "main.py" (echo   [✓] main.py) else (echo   [✗] main.py 缺失)
if exist "game_platform\" (echo   [✓] game_platform\) else (echo   [✗] game_platform\ 缺失)
if exist "requirements.txt" (echo   [✓] requirements.txt) else (echo   [✗] requirements.txt 缺失)

echo.
echo ========================================
pause

