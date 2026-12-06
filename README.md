# ms-node

Custom node image for MS HOST (host.meerasolution.com), built because the
stock eooce/jynn77 nodejs images download the proxy core and cloudflared at
container startup and on MS HOST those downloaded binaries never run
(tunnel stays Cloudflare error 1033 on every tunnel tried).

This image bakes the same two binaries (xray core + cloudflared) in at
build time and starts them directly from a shell entrypoint. No runtime
download, no node child_process.

## Use

MS HOST project image: `ghcr.io/langhakka/ms-node:latest`

Environment variables (set in the MS HOST project, never in this repo):

| Var | Meaning |
| --- | --- |
| `UUID` | node UUID |
| `ARGO_AUTH` | Cloudflare tunnel token |
| `ARGO_DOMAIN` | tunnel public hostname, e.g. `deep.adg007.kdns.fr` |
| `ARGO_PORT` | xray listen port, default `8001` (tunnel service points here) |
| `CFIP` | subscription front domain, default `saas.sin.fan` |
| `PORT` | http port serving `/sub`, default `3000` |

The tunnel's public hostname must point its service at
`http://localhost:8001`. The subscription at `/sub` keeps the same
vless/vmess/trojan format as the eooce script, so existing clients work
unchanged.

## Build

Push to `main` (or run the workflow manually) and GitHub Actions builds
and pushes `ghcr.io/langhakka/ms-node:latest`. If MS HOST cannot pull the
image, check the package visibility on GitHub (Packages → ms-node → make
public).
