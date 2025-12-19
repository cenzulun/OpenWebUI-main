#!/bin/bash

# Open WebUI Extensions System Verification Script
# This script helps you verify that the extensions system is working correctly

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}=========================================${NC}"
echo -e "${BLUE}  Open WebUI Extensions Verification${NC}"
echo -e "${BLUE}=========================================${NC}"
echo ""

# Check if services are running
check_service() {
    local service=$1
    local url=$2

    echo -n "Checking $service... "

    if curl -s -f "$url" > /dev/null 2>&1; then
        echo -e "${GREEN}OK${NC}"
        return 0
    else
        echo -e "${RED}FAILED${NC}"
        return 1
    fi
}

# Test 1: Check if services are running
echo -e "${YELLOW}Test 1: Checking services...${NC}"
echo ""

services_ok=true

if ! check_service "Open WebUI" "http://localhost:3000"; then
    services_ok=false
fi

if ! check_service "Ollama" "http://localhost:11434/api/tags"; then
    echo -e "${YELLOW}Note: Ollama not running (optional)${NC}"
fi

if [ "$services_ok" = false ]; then
    echo ""
    echo -e "${RED}Some services are not running. Please start the services first:${NC}"
    echo "  ./start-extensions.sh"
    exit 1
fi

echo ""

# Test 2: Check extensions API
echo -e "${YELLOW}Test 2: Checking extensions API...${NC}"
echo ""

extensions_response=$(curl -s http://localhost:3000/api/v1/extensions/ || echo "")

if [ -z "$extensions_response" ]; then
    echo -e "${RED}FAILED: Extensions API not responding${NC}"
    exit 1
fi

# Check if jq is available
if ! command -v jq &> /dev/null; then
    echo -e "${YELLOW}Installing jq for better output...${NC}"
    if command -v apt-get &> /dev/null; then
        sudo apt-get update && sudo apt-get install -y jq
    elif command -v brew &> /dev/null; then
        brew install jq
    else
        echo -e "${YELLOW}Please install jq manually for better output${NC}"
    fi
fi

# Display extensions status
if command -v jq &> /dev/null; then
    echo -e "${BLUE}Extensions Status:${NC}"
    echo "$extensions_response" | jq '.extensions | to_entries[] | {name: .value.name, enabled: .value.enabled}' 2>/dev/null || echo "$extensions_response"
else
    echo "$extensions_response"
fi

echo ""

# Test 3: Check individual extensions
echo -e "${YELLOW}Test 3: Checking individual extensions...${NC}"
echo ""

extensions_ok=true

# Check Qwen Coder
qwen_enabled=$(echo "$extensions_response" | grep -o '"qwen_coder".*"enabled":[^,]*' | grep -o 'true' || echo "false")
if [ "$qwen_enabled" = "true" ]; then
    echo -e "  Qwen2.5-Coder: ${GREEN}Enabled${NC}"
else
    echo -e "  Qwen2.5-Coder: ${YELLOW}Disabled${NC} (optional)"
fi

# Check LLMLingua
llmlingua_enabled=$(echo "$extensions_response" | grep -o '"llmlingua".*"enabled":[^,]*' | grep -o 'true' || echo "false")
if [ "$llmlingua_enabled" = "true" ]; then
    echo -e "  LLMLingua: ${GREEN}Enabled${NC}"
else
    echo -e "  LLMLingua: ${RED}Disabled${NC}"
    extensions_ok=false
fi

# Check Code Executor
code_exec_enabled=$(echo "$extensions_response" | grep -o '"code_executor".*"enabled":[^,]*' | grep -o 'true' || echo "false")
if [ "$code_exec_enabled" = "true" ]; then
    echo -e "  Code Executor: ${GREEN}Enabled${NC}"
else
    echo -e "  Code Executor: ${YELLOW}Disabled${NC} (optional)"
fi

# Check Source Mapper
source_mapper_enabled=$(echo "$extensions_response" | grep -o '"source_mapper".*"enabled":[^,]*' | grep -o 'true' || echo "false")
if [ "$source_mapper_enabled" = "true" ]; then
    echo -e "  Source Mapper: ${GREEN}Enabled${NC}"
else
    echo -e "  Source Mapper: ${YELLOW}Disabled${NC} (should be enabled by default)"
fi

echo ""

# Test 4: Create test files
echo -e "${YELLOW}Test 4: Creating test files...${NC}"
echo ""

# Create test Python file
cat > /tmp/test_code.py << 'EOF'
def fibonacci(n):
    """Calculate the nth Fibonacci number"""
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)

def main():
    """Main function"""
    for i in range(10):
        result = fibonacci(i)
        print(f"fibonacci({i}) = {result}")

if __name__ == "__main__":
    main()
EOF

echo -e "  Created: /tmp/test_code.py"

# Create test text file
cat > /tmp/test_document.txt << 'EOF'
这是一个测试文档，用于验证 LLMLingua 压缩功能。

这个文档包含多个段落和句子，我们想要测试分层压缩是否正常工作。

第一段包含了基本的介绍信息，用于测试文档的初步处理。

第二段包含了更详细的内容，可以用于验证压缩算法的效果。

第三段包含了总结性的信息，帮助理解文档的整体结构。

第四段可以包含额外的细节，用于测试长文档的处理能力。

第五段是最后一个段落，用于验证文档的完整性。
EOF

echo -e "  Created: /tmp/test_document.txt"

echo ""

# Test 5: Upload test files
echo -e "${YELLOW}Test 5: Testing file upload (requires manual verification)...${NC}"
echo ""

echo -e "${BLUE}To verify the extensions are working:${NC}"
echo ""
echo -e "1. Open http://localhost:3000 in your browser"
echo -e "2. Upload the following test files:"
echo -e "   - /tmp/test_code.py (tests Qwen2.5-Coder)"
echo -e "   - /tmp/test_document.txt (tests LLMLingua)"
echo -e "3. Check that files are processed successfully"
echo -e "4. Check the API for results:"
echo -e "   curl http://localhost:3000/api/v1/files/ | jq"
echo ""

# Final summary
echo -e "${BLUE}=========================================${NC}"
echo -e "${BLUE}  Verification Summary${NC}"
echo -e "${BLUE}=========================================${NC}"
echo ""

if [ "$extensions_ok" = true ]; then
    echo -e "${GREEN}✓ Extensions system is properly configured${NC}"
    echo ""
    echo -e "${BLUE}Next steps:${NC}"
    echo "1. Upload test files via the web interface"
    echo "2. Monitor processing in the logs:"
    echo "   docker logs open-webui-extensions -f"
    echo "3. Check processing results via API"
    echo ""
    echo -e "${GREEN}Verification completed successfully!${NC}"
else
    echo -e "${YELLOW}⚠ Extensions system has some issues${NC}"
    echo ""
    echo -e "${BLUE}Please check:${NC}"
    echo "1. Environment variables are correctly set"
    echo "2. Services are restarted after configuration changes"
    echo "3. See EXTENSIONS_VERIFICATION.md for detailed troubleshooting"
    echo ""
fi

# Cleanup
rm -f /tmp/test_code.py /tmp/test_document.txt

echo ""
echo -e "${BLUE}For more information, see:${NC}"
echo "  - EXTENSIONS_VERIFICATION.md (detailed guide)"
echo "  - backend/open_webui/extensions/README.md (technical docs)"
