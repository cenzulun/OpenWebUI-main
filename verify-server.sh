#!/bin/bash

# Open WebUI Extensions System - Server Verification Script

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}=========================================${NC}"
echo -e "${BLUE}  Open WebUI Extensions - Server Verify${NC}"
echo -e "${BLUE}=========================================${NC}"
echo ""

# Check services
echo -e "${YELLOW}Checking services...${NC}"

services_ok=true

echo -n "Open WebUI (3000)... "
if curl -s -f http://localhost:3000 > /dev/null 2>&1; then
    echo -e "${GREEN}OK${NC}"
else
    echo -e "${RED}FAILED${NC}"
    services_ok=false
fi

echo -n "Ollama API (11434)... "
if curl -s -f http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo -e "${GREEN}OK${NC}"
else
    echo -e "${RED}FAILED${NC}"
    services_ok=false
fi

if [ "$services_ok" = false ]; then
    echo ""
    echo -e "${RED}Services not running. Start them with:${NC}"
    echo "  ./start-server.sh"
    exit 1
fi

echo ""

# Check extensions
echo -e "${YELLOW}Checking extensions...${NC}"
extensions_response=$(curl -s http://localhost:3000/api/v1/extensions/ || echo "")

if [ -z "$extensions_response" ]; then
    echo -e "${RED}Extensions API not responding${NC}"
    exit 1
fi

# Install jq if needed
if ! command -v jq &> /dev/null; then
    echo -e "${YELLOW}Installing jq...${NC}"
    if command -v apt-get &> /dev/null; then
        sudo apt-get update && sudo apt-get install -y jq
    elif command -v brew &> /dev/null; then
        brew install jq
    fi
fi

# Display extensions
if command -v jq &> /dev/null; then
    echo -e "${BLUE}Extensions Status:${NC}"
    echo "$extensions_response" | jq '.extensions | to_entries[] | {name: .value.name, enabled: .value.enabled}' 2>/dev/null
else
    echo "$extensions_response"
fi

echo ""
echo -e "${GREEN}✓ Server verification completed${NC}"
echo ""
echo -e "${BLUE}Next steps:${NC}"
echo "1. Pull Qwen2.5-Coder 7B model:"
echo "   docker exec -it open-webui-ollama-server ollama pull qwen2.5-coder:7b"
echo "2. Upload test files via http://localhost:3000"
echo "3. Check logs: docker logs -f open-webui-extensions-server"
