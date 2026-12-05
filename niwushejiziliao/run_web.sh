#!/usr/bin/env bash
# 以网页模式启动 Mock Mate（仅监听本机 127.0.0.1:8550，通过 SSH 端口转发访问）
cd "$(dirname "$0")"
PY=/data/users/zzp/envs/mockmate/bin/python
PORT=${PORT:-8550}

old=$(pgrep -f "^$PY app.py")
[ -n "$old" ] && kill $old && sleep 2

export FLET_FORCE_WEB_SERVER=true FLET_SERVER_IP=127.0.0.1 FLET_SERVER_PORT=$PORT
export FLET_SECRET_KEY=${FLET_SECRET_KEY:-$(head -c 24 /dev/urandom | base64)}   # 简历上传需要
nohup $PY app.py > /tmp/mockmate.log 2>&1 &
echo "started pid $!  ->  http://127.0.0.1:$PORT  (log: /tmp/mockmate.log)"
