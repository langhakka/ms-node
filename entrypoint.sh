#!/bin/bash
# Start xray + cloudflared (both baked into the image) and serve /sub.
# xray logs to /app/xray.log, cloudflared to /app/cloudflared.log;
# python http.server stays in the foreground so the container stays up.
set -u

python3 /app/gen.py || exit 1
# Bitsreef 容器内 DNS（127.0.0.11）是坏的：cloudflared 解析 region1.v2.argotunnel.com 直接
# connection refused，隧道永远连不上。改用公共 DNS 并强制走 TCP 解析。
printf 'nameserver 1.1.1.1\nnameserver 8.8.8.8\noptions use-vc\n' > /etc/resolv.conf 2>/dev/null || echo "WARNING: cannot write /etc/resolv.conf" >&2

if [ -n "${ARGO_AUTH:-}" ]; then
  /app/bot tunnel --edge-ip-version auto --no-autoupdate --protocol http2 run --token "$ARGO_AUTH" > /app/www/cloudflared.log 2>&1 &
  echo "cloudflared pid $!"
else
  echo "WARNING: ARGO_AUTH is empty, tunnel not started" >&2
fi

/app/web -c /app/config.json > /app/xray.log 2>&1 &
echo "xray pid $!"

exec python3 -m http.server "${PORT:-3000}" --directory /app/www
