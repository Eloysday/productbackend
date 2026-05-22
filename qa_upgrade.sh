#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "${SCRIPT_DIR}"

COMPOSE_FILE="docker-compose.qa.yml"
BACKEND_SERVICE="lumos_fastumi_data_market-app"
DB_FILE="/var/www/data-market-test/data/database.sqlite"
BACKUP_DIR="/var/backups/lumos_fastumi_data_market/qa"

echo "[1/5] 备份 QA 数据库..."
if [ -f "${DB_FILE}" ]; then
  mkdir -p "${BACKUP_DIR}"
  backup_file="${BACKUP_DIR}/database.sqlite.bak-$(date +%Y%m%d-%H%M%S)"
  cp "${DB_FILE}" "${backup_file}"
  echo "已备份到 ${backup_file}"
else
  echo "数据库文件不存在，跳过备份：${DB_FILE}"
fi

echo "[2/5] 强制同步到远端 develop（会丢弃本地未提交修改和未跟踪文件）..."
git fetch origin
git checkout -f develop
git reset --hard origin/develop
git clean -fd

echo "[3/5] 重建后端镜像..."
docker compose -f "${COMPOSE_FILE}" build --pull=false "${BACKEND_SERVICE}"

echo "[4/5] 重新构建并发布前端..."
docker compose -f "${COMPOSE_FILE}" run --rm frontend-build

echo "[5/5] 重启后端容器..."
docker compose -f "${COMPOSE_FILE}" up -d --no-build "${BACKEND_SERVICE}"

docker compose -f "${COMPOSE_FILE}" ps

echo "升级完成"
