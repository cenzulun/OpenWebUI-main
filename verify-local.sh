#!/bin/bash

# Open WebUI Extensions System - Local Windows Verification Script

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}=========================================${NC}"
echo -e "${BLUE}  Open WebUI Extensions - Local Verify${NC}"
echo -e "${BLUE}=========================================${NC}"
echo ""

# Check local Ollama
echo -e "${YELLOW}Checking local Ollama...${NC}"

echo -n "Local Ollama (11434)... "
if curl -s -f http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo -e "${GREEN}OK${NC}"
else
    echo -e "${RED}FAILED${NC}"
    echo ""
    echo -e "${YELLOW}Please start local Ollama first:${NC}"
    echo "1. Open a terminal"
    echo "2. Run: ollama serve"
    echo "3. In another terminal, run: ollama pull qwen2.5-coder:0.5b"
    echo "4. Then run this script again"
    exit 1
fi

# Check Open WebUI
echo ""
echo -e "${YELLOW}Checking Open WebUI...${NC}"

echo -n "Open WebUI (3000)... "
if curl -s -f http://localhost:3000 > /dev/null 2>&1; then
    echo -e "${GREEN}OK${NC}"
else
    echo -e "${RED}FAILED${NC}"
    echo ""
    echo -e "${YELLOW}Start Open WebUI with:${NC}"
    echo "  ./start-local.sh"
    exit 1
fi

# Check extensions
echo ""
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

# Check models
echo ""
echo -e "${BLUE}Installed Ollama models:${NC}"
ollama list

echo ""
echo -e "${GREEN}✓ Local verification completed${NC}"
echo ""
echo -e "${BLUE}Next steps:${NC}"
echo "1. Open http://localhost:3000 in your browser"
echo "2. Upload test files"
echo "3. Check logs: docker logs -f open-webui-extensions-local"
