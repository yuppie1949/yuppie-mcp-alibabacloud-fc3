#!/bin/bash
set -e

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# 切换到仓库根目录，保证在任意目录执行都生效
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

# MCP Inspector 默认只透传白名单环境变量，这里将当前 shell 中的 ALIBABA_CLOUD_* 显式透传
VARS=(
    ALIBABA_CLOUD_ACCESS_KEY_ID
    ALIBABA_CLOUD_ACCESS_KEY_SECRET
    ALIBABA_CLOUD_ACCOUNT_ID
    ALIBABA_CLOUD_REGION
    ALIBABA_CLOUD_SECURITY_TOKEN
)

ENV_ARGS=()
PASSED=()
for var in "${VARS[@]}"; do
    val="${!var}"
    if [ -n "$val" ]; then
        ENV_ARGS+=(-e "${var}=${val}")
        PASSED+=("$var")
    fi
done

echo -e "${GREEN}=== 启动 MCP Inspector 本地调试 ===${NC}"
if [ ${#PASSED[@]} -gt 0 ]; then
    echo -e "已透传环境变量: ${PASSED[*]}"
elif [ -s ".env" ]; then
    echo -e "未检测到 shell 环境变量，将使用 .env 文件"
else
    echo -e "${YELLOW}提示: 未检测到 ALIBABA_CLOUD_* 环境变量且 .env 为空，调用工具时需在 Inspector 页面中配置${NC}"
fi

exec npx @modelcontextprotocol/inspector "${ENV_ARGS[@]}" uv run yuppie-mcp-alibabacloud-fc3
