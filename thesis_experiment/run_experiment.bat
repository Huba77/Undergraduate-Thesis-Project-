@echo off
chcp 65001 >nul
echo ========================================
echo 8D超混沌图像加密实验
echo ========================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到Python，请先安装Python 3.7+
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [1/3] 检查Python版本...
python --version
echo.

echo [2/3] 安装依赖项...
pip install -r requirements.txt
if errorlevel 1 (
    echo [警告] 依赖安装可能出现问题，尝试继续...
)
echo.

echo [3/3] 运行实验...
echo.
python main.py %1
echo.

echo ========================================
echo 实验完成！
echo 结果保存在 results/ 目录中
echo ========================================
pause
