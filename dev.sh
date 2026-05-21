#!/bin/sh
# 启动开发环境，Ctrl+C 停止所有服务

cleanup() {
    printf "\n\n正在停止所有服务...\n"
    docker compose -f docker-compose.dev.yml down
    exit 0
}
trap cleanup INT TERM

# 启动服务
docker compose -f docker-compose.dev.yml up -d

printf "\n等待服务就绪"

# 等待后端
until curl -sf http://localhost:8006/ > /dev/null 2>&1; do
    printf "."
    sleep 2
done

# 等待前端（首次 pnpm install 需要更长时间）
until curl -sf http://localhost:3000/ > /dev/null 2>&1; do
    printf "."
    sleep 3
done

printf "\n\n"
printf "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
printf "  前端      http://localhost:3000\n"
printf "  后端 API  http://localhost:8006\n"
printf "  Swagger   http://localhost:8006/docs\n"
printf "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
printf "  Ctrl+C 停止所有服务\n"
printf "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"

# 保持连接并持续输出日志
docker compose -f docker-compose.dev.yml logs -f &
LOGS_PID=$!
wait $LOGS_PID
