#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "${SCRIPT_DIR}"

COMPOSE_FILE="docker-compose.qa.yml"
BACKEND_SERVICE="lumos_fastumi_data_market-app"

echo "[1/4] 强制同步到远端 develop（会丢弃本地未提交修改和未跟踪文件）..."
git fetch origin
git checkout -f develop
git reset --hard origin/develop
git clean -fd

echo "[2/4] 重建后端镜像..."
docker compose -f "${COMPOSE_FILE}" build --pull=false "${BACKEND_SERVICE}"

echo "[3/4] 重新构建并发布前端..."
docker compose -f "${COMPOSE_FILE}" run --rm frontend-build

echo "[4/4] 重启后端容器..."
docker compose -f "${COMPOSE_FILE}" up -d --no-build "${BACKEND_SERVICE}"

docker compose -f "${COMPOSE_FILE}" ps

echo "升级完成"
