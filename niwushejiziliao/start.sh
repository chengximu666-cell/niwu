#!/usr/bin/env bash
# Mock Mate 一键启动（Linux / macOS）
#   ./start.sh            网页模式，浏览器打开 http://127.0.0.1:8550
#   PORT=9000 ./start.sh  换端口
#   HOST=0.0.0.0 ./start.sh  允许局域网访问
#   ./start.sh desktop    桌面窗口模式（需要图形界面）
set -e
cd "$(dirname "$0")"

PORT=${PORT:-8550}
HOST=${HOST:-127.0.0.1}
VENV=.venv

# 1. 首次运行：创建虚拟环境并安装依赖
if [ ! -x "$VENV/bin/python" ]; then
  PYBIN=$(command -v python3 || command -v python)
  [ -z "$PYBIN" ] && { echo "未找到 python3，请先安装 Python 3.10~3.13"; exit 1; }
  echo ">> 创建虚拟环境 $VENV ($($PYBIN -V))"
  "$PYBIN" -m venv "$VENV"
  "$VENV/bin/python" -m pip install -U pip -q
  echo ">> 安装依赖（首次约 1~3 分钟）"
  "$VENV/bin/python" -m pip install -r requirements-run.txt
fi
PY="$VENV/bin/python"

mkdir -p uploads files/reports

# 2. 桌面模式
if [ "$1" = "desktop" ]; then
  exec "$PY" app.py
fi

# 3. 网页模式（前台运行，Ctrl+C 停止）
export FLET_FORCE_WEB_SERVER=true FLET_SERVER_IP=$HOST FLET_SERVER_PORT=$PORT
export FLET_SECRET_KEY=${FLET_SECRET_KEY:-$(head -c 24 /dev/urandom | base64)}  # 简历上传需要
echo ">> 启动中：浏览器打开 http://127.0.0.1:$PORT   (Ctrl+C 停止)"
exec "$PY" app.py
