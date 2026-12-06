# Custom node image for MS HOST (host.meerasolution.com)
#
# Why this exists: the stock eooce/jynn77 nodejs images download the proxy
# core (xray) and cloudflared at container startup, and on MS HOST those
# downloaded binaries never actually run (no cloudflared process, tunnel
# stays 1033 on every tunnel tried). This image bakes the same two binaries
# into the image at build time and starts them directly from a shell
# entrypoint, so there is no runtime download and no node child_process.
#
# Runtime env vars (set in the MS HOST project, never baked into the image):
#   UUID         node UUID (same value already in the project)
#   ARGO_AUTH    Cloudflare tunnel token
#   ARGO_DOMAIN  tunnel public hostname, e.g. deep.adg007.kdns.fr
#   ARGO_PORT    xray listen port, default 8001 (tunnel service points here)
#   CFIP         subscription front domain, default saas.sin.fan
#   PORT         http port serving /sub, default 3000

FROM debian:bookworm-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends python3 ca-certificates curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Bake the proxy core (xray, "web") and cloudflared ("bot") into the image.
# Same binaries the eooce script downloads at runtime; primary + backup host.
RUN (curl -fsSL -o /app/web https://amd64.oooen.com/web \
      || curl -fsSL -o /app/web https://amd64.ssss.nyc.mn/web) \
    && (curl -fsSL -o /app/bot https://amd64.oooen.com/bot \
      || curl -fsSL -o /app/bot https://amd64.ssss.nyc.mn/bot) \
    && test "$(stat -c%s /app/web)" -gt 10000000 \
    && test "$(stat -c%s /app/bot)" -gt 10000000 \
    && chmod 755 /app/web /app/bot

COPY gen.py entrypoint.sh /app/
RUN chmod 755 /app/entrypoint.sh \
    && mkdir -p /app/www \
    && chmod 777 /app /app/www

ENV PORT=3000 ARGO_PORT=8001
EXPOSE 3000
CMD ["/app/entrypoint.sh"]
