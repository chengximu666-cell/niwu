@echo off
chcp 65001 >nul
REM Mock Mate 一键启动（Windows）：双击运行，弹出桌面窗口
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo ^>^> 创建虚拟环境并安装依赖（首次约 1~3 分钟）
  python -m venv .venv || (echo 未找到 python，请先安装 Python 3.10~3.13 并勾选 Add to PATH & pause & exit /b 1)
  .venv\Scripts\python.exe -m pip install -U pip -q
  .venv\Scripts\python.exe -m pip install -r requirements-run.txt || (pause & exit /b 1)
)
if not exist uploads mkdir uploads
.venv\Scripts\python.exe app.py
pause
