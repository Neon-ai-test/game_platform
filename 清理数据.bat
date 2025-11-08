@echo off
chcp 65001 >nul
title 清理游戏平台数据

echo ========================================
echo 游戏平台 - 数据清理
echo ========================================
echo.
echo 警告：此操作将删除所有游戏数据和平台设置！
echo.
echo 将删除以下内容：
echo   - 数据库文件 (data\platform.db)
echo   - 所有游戏进度和分数
echo   - 平台设置（窗口大小、音量等）
echo.
set /p confirm=确定要继续吗？(Y/N): 

if /i "%confirm%" neq "Y" (
    echo.
    echo 操作已取消
    pause
    exit /b 0
)

echo.
echo 正在清理...

if exist "data\platform.db" (
    del /f /q "data\platform.db"
    echo [✓] 已删除数据库文件
) else (
    echo [提示] 数据库文件不存在
)

if exist "data\platform.db-journal" (
    del /f /q "data\platform.db-journal"
)

echo.
echo ========================================
echo [✓] 数据清理完成！
echo ========================================
echo.
echo 下次启动时将创建新的数据库
pause

