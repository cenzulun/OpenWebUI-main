#!/bin/bash

# Open WebUI Extensions System Startup Script
# This script helps you start Open WebUI with the extensions system enabled

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}=========================================${NC}"
echo -e "${BLUE}  Open WebUI Extensions System${NC}"
echo -e "${BLUE}=========================================${NC}"
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo -e "${RED}Error: Docker is not running. Please start Docker first.${NC}"
    exit 1
fi

# Check if Docker Compose is available
if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    echo -e "${RED}Error: Docker Compose is not installed.${NC}"
    exit 1
fi

# Function to start with Ollama
start_with_ollama() {
    echo -e "${YELLOW}Starting Open WebUI with Ollama...${NC}"
    echo ""

    # Check if Ollama image exists, if not pull it
    if ! docker image inspect ollama/ollama:latest &> /dev/null; then
        echo -e "${YELLOW}Pulling Ollama image...${NC}"
        docker pull ollama/ollama:latest
    fi

    # Start services
    docker-compose -f docker-compose.extensions.yaml up -d

    echo ""
    echo -e "${GREEN}Services started successfully!${NC}"
    echo ""
    echo -e "${BLUE}Services:${NC}"
    echo "  - Open WebUI: http://localhost:3000"
    echo "  - Ollama API: http://localhost:11434"
    echo ""
    echo -e "${YELLOW}Next steps:${NC}"
    echo "1. Open http://localhost:3000 in your browser"
    echo "2. Pull Qwen2.5-Coder model:"
    echo "   docker exec -it open-webui-ollama ollama pull qwen2.5-coder:7b"
    echo "3. Test the extensions system"
    echo ""
}

# Function to start without Ollama
start_without_ollama() {
    echo -e "${YELLOW}Starting Open WebUI (without embedded Ollama)...${NC}"
    echo ""

    # Create a temporary compose file without Ollama
    cat > docker-compose.extensions.no-ollama.yaml << 'EOF'
version: '3.8'

services:
  open-webui:
    build:
      context: .
      dockerfile: Dockerfile
    image: open-webui:extensions
    container_name: open-webui-extensions
    restart: unless-stopped
    ports:
      - "3000:8080"
    environment:
      - EXTENSION_QWEN_CODER_ENABLED=false
      - EXTENSION_LLMLINGUA_ENABLED=true
      - EXTENSION_LLMLINGUA_COMPRESSION_RATIO=0.5
      - EXTENSION_CODE_EXECUTOR_ENABLED=true
      - EXTENSION_SOURCE_MAPPER_ENABLED=true
      - OLLAMA_BASE_URL=http://host.docker.internal:11434
      - WEBUI_SECRET_KEY=your-secret-key-here
    volumes:
      - open-webui:/app/backend/data
    extra_hosts:
      - "host.docker.internal:host-gateway"
    networks:
      - open-webui-network

volumes:
  open-webui:
    driver: local

networks:
  open-webui-network:
    driver: bridge
EOF

    docker-compose -f docker-compose.extensions.no-ollama.yaml up -d

    echo ""
    echo -e "${GREEN}Open WebUI started successfully!${NC}"
    echo ""
    echo -e "${BLUE}Service:${NC}"
    echo "  - Open WebUI: http://localhost:3000"
    echo ""
    echo -e "${YELLOW}Note:${NC} Qwen2.5-Coder is disabled. Enable it after setting up external Ollama."
    echo ""
}

# Function to show logs
show_logs() {
    echo -e "${YELLOW}Showing logs...${NC}"
    echo "Press Ctrl+C to stop viewing logs"
    echo ""
    docker-compose -f docker-compose.extensions.yaml logs -f
}

# Function to stop services
stop_services() {
    echo -e "${YELLOW}Stopping services...${NC}"
    docker-compose -f docker-compose.extensions.yaml down
    echo -e "${GREEN}Services stopped.${NC}"
}

# Function to check status
check_status() {
    echo -e "${BLUE}Checking service status...${NC}"
    echo ""
    docker-compose -f docker-compose.extensions.yaml ps
    echo ""
    echo -e "${BLUE}Checking extensions...${NC}"
    curl -s http://localhost:3000/api/v1/extensions/ | jq '.' 2>/dev/null || echo "Extensions API not available yet"
}

# Function to pull Qwen model
pull_qwen_model() {
    echo -e "${YELLOW}Pulling Qwen2.5-Coder model...${NC}"
    echo "This may take several minutes depending on your internet connection."
    echo ""
    docker exec -it open-webui-ollama ollama pull qwen2.5-coder:7b
    echo -e "${GREEN}Model downloaded successfully!${NC}"
}

# Main menu
while true; do
    echo -e "${BLUE}Choose an option:${NC}"
    echo "1) Start with Ollama (full features)"
    echo "2) Start without Ollama (basic features only)"
    echo "3) Show logs"
    echo "4) Check status"
    echo "5) Pull Qwen2.5-Coder model"
    echo "6) Stop all services"
    echo "7) Exit"
    echo ""
    read -p "Enter your choice [1-7]: " choice
    echo ""

    case $choice in
        1)
            start_with_ollama
            ;;
        2)
            start_without_ollama
            ;;
        3)
            show_logs
            ;;
        4)
            check_status
            ;;
        5)
            pull_qwen_model
            ;;
        6)
            stop_services
            ;;
        7)
            echo -e "${GREEN}Goodbye!${NC}"
            exit 0
            ;;
        *)
            echo -e "${RED}Invalid option. Please try again.${NC}"
            ;;
    esac

    echo ""
    read -p "Press Enter to continue..."
    clear
done
