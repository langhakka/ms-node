#!/usr/bin/env python3
"""Generate xray config.json and the subscription file from env vars.

Replicates the eooce/nodejs-argo layout exactly (same inbounds, same
subscription link format), so existing clients keep working with no change.
Secrets (UUID / ARGO_AUTH) come from the environment only.
"""

import base64
import json
import os

UUID = os.environ.get("UUID", "")
DOMAIN = os.environ.get("ARGO_DOMAIN", "")
ARGO_PORT = int(os.environ.get("ARGO_PORT", "8001"))
CFIP = os.environ.get("CFIP", "saas.sin.fan")

if not UUID:
    raise SystemExit("UUID env var is required")
if not DOMAIN:
    raise SystemExit("ARGO_DOMAIN env var is required")

config = {
    "log": {"access": "/dev/null", "error": "/dev/null", "loglevel": "none"},
    "inbounds": [
        {
            "tag": "vless-fallback-in",
            "port": ARGO_PORT,
            "listen": "::",
            "protocol": "vless",
            "settings": {
                "clients": [{"id": UUID, "flow": "xtls-rprx-vision"}],
                "decryption": "none",
                "fallbacks": [
                    {"dest": 3001},
                    {"path": "/vless-argo", "dest": 3002},
                    {"path": "/vmess-argo", "dest": 3003},
                    {"path": "/trojan-argo", "dest": 3004},
                ],
            },
            "streamSettings": {"network": "tcp"},
        },
        {
            "tag": "vless-tcp-in",
            "port": 3001,
            "listen": "127.0.0.1",
            "protocol": "vless",
            "settings": {"clients": [{"id": UUID}], "decryption": "none"},
            "streamSettings": {"network": "tcp", "security": "none"},
        },
        {
            "tag": "vless-ws-in",
            "port": 3002,
            "listen": "127.0.0.1",
            "protocol": "vless",
            "settings": {"clients": [{"id": UUID, "level": 0}], "decryption": "none"},
            "streamSettings": {
                "network": "ws",
                "security": "none",
                "wsSettings": {"path": "/vless-argo"},
            },
            "sniffing": {
                "enabled": True,
                "destOverride": ["http", "tls", "quic"],
                "metadataOnly": False,
            },
        },
        {
            "tag": "vmess-ws-in",
            "port": 3003,
            "listen": "127.0.0.1",
            "protocol": "vmess",
            "settings": {"clients": [{"id": UUID, "alterId": 0}]},
            "streamSettings": {
                "network": "ws",
                "wsSettings": {"path": "/vmess-argo"},
            },
            "sniffing": {
                "enabled": True,
                "destOverride": ["http", "tls", "quic"],
                "metadataOnly": False,
            },
        },
        {
            "tag": "trojan-ws-in",
            "port": 3004,
            "listen": "127.0.0.1",
            "protocol": "trojan",
            "settings": {"clients": [{"password": UUID}]},
            "streamSettings": {
                "network": "ws",
                "security": "none",
                "wsSettings": {"path": "/trojan-argo"},
            },
            "sniffing": {
                "enabled": True,
                "destOverride": ["http", "tls", "quic"],
                "metadataOnly": False,
            },
        },
    ],
    "dns": {"servers": ["https+local://8.8.8.8/dns-query"]},
    "outbounds": [
        {"protocol": "freedom", "tag": "direct"},
        {"protocol": "blackhole", "tag": "block"},
    ],
}

with open("/app/config.json", "w") as f:
    json.dump(config, f)

vless = (
    f"vless://{UUID}@{CFIP}:443?encryption=none&security=tls"
    f"&sni={DOMAIN}&fp=firefox&type=ws&host={DOMAIN}"
    f"&path=%2Fvless-argo%3Fed%3D2560#IN-Jio"
)
vmess_obj = {
    "v": "2",
    "ps": "IN-Jio",
    "add": CFIP,
    "port": 443,
    "id": UUID,
    "aid": "0",
    "scy": "none",
    "net": "ws",
    "type": "none",
    "host": DOMAIN,
    "path": "/vmess-argo?ed=2560",
    "tls": "tls",
    "sni": DOMAIN,
    "alpn": "",
    "fp": "firefox",
}
vmess = "vmess://" + base64.b64encode(
    json.dumps(vmess_obj, separators=(",", ":")).encode()
).decode()
trojan = (
    f"trojan://{UUID}@{CFIP}:443?security=tls"
    f"&sni={DOMAIN}&fp=firefox&type=ws&host={DOMAIN}"
    f"&path=%2Ftrojan-argo%3Fed%3D2560#IN-Jio"
)

sub = base64.b64encode("\n".join([vless, vmess, trojan]).encode()).decode()
os.makedirs("/app/www", exist_ok=True)
with open("/app/www/sub", "w") as f:
    f.write(sub)
with open("/app/www/index.html", "w") as f:
    f.write("ok<br><a href=\"/sub\">/sub</a>\n")

print(f"config.json + sub written for {DOMAIN} (port {ARGO_PORT})")
