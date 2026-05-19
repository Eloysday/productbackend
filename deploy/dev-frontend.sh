#!/bin/sh
set -eu

SRC_DIR="${SRC_DIR:-/workspace/frontend}"
BACKEND_URL="${BACKEND_URL:-http://fastapi-app:8000}"
DEV_SERVER_PORT="${DEV_SERVER_PORT:-5173}"

cd "${SRC_DIR}"

if [ -f package.json ] && node -e "const p=require('./package.json'); process.exit(p.scripts && p.scripts.dev ? 0 : 1)"; then
  if [ -f package-lock.json ]; then
    npm ci
  else
    npm install --no-package-lock
  fi

  npm run dev -- --host 0.0.0.0
  exit 0
fi

echo "No package.json dev script found. Starting static dev server on ${DEV_SERVER_PORT}."

cat > /tmp/data-market-static-dev-server.mjs <<'EOF'
import http from "node:http";
import { createReadStream, existsSync, statSync } from "node:fs";
import { extname, join, normalize } from "node:path";

const root = process.cwd();
const port = Number(process.env.DEV_SERVER_PORT || 5173);
const backend = new URL(process.env.BACKEND_URL || "http://fastapi-app:8000");

const contentTypes = {
  ".html": "text/html; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".svg": "image/svg+xml",
  ".ico": "image/x-icon",
};

function proxyApi(req, res) {
  const options = {
    protocol: backend.protocol,
    hostname: backend.hostname,
    port: backend.port,
    method: req.method,
    path: req.url,
    headers: {
      ...req.headers,
      host: backend.host,
    },
  };

  const proxyReq = http.request(options, (proxyRes) => {
    res.writeHead(proxyRes.statusCode || 502, proxyRes.headers);
    proxyRes.pipe(res);
  });

  proxyReq.on("error", (error) => {
    res.writeHead(502, { "content-type": "text/plain; charset=utf-8" });
    res.end(`Backend proxy error: ${error.message}`);
  });

  req.pipe(proxyReq);
}

function serveFile(req, res) {
  const url = new URL(req.url || "/", "http://localhost");
  const decodedPath = decodeURIComponent(url.pathname);
  const normalizedPath = normalize(decodedPath)
    .replace(/^(\.\.([/\\]|$))+/, "")
    .replace(/^[/\\]+/, "");
  let filePath = join(root, normalizedPath);

  if (!existsSync(filePath) || statSync(filePath).isDirectory()) {
    filePath = join(root, "index.html");
  }

  if (!existsSync(filePath)) {
    res.writeHead(404, { "content-type": "text/plain; charset=utf-8" });
    res.end("Not found");
    return;
  }

  const contentType = contentTypes[extname(filePath)] || "application/octet-stream";
  res.writeHead(200, { "content-type": contentType });
  createReadStream(filePath).pipe(res);
}

http.createServer((req, res) => {
  if ((req.url || "").startsWith("/api/")) {
    proxyApi(req, res);
    return;
  }

  serveFile(req, res);
}).listen(port, "0.0.0.0", () => {
  console.log(`Frontend dev server: http://0.0.0.0:${port}`);
  console.log(`Proxying /api to ${backend.href}`);
});
EOF

node /tmp/data-market-static-dev-server.mjs
