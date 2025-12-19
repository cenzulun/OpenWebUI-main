#!/bin/bash

# Open WebUI Extensions System - Server Version Startup Script
# This script starts Open WebUI with extensions system on a server
# Uses 7B model + embedded Ollama

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}=========================================${NC}"
echo -e "${BLUE}  Open WebUI Extensions - Server Setup${NC}"
echo -e "${BLUE}=========================================${NC}"
echo ""
echo -e "${BLUE}Configuration:${NC}"
echo "  - Model: qwen2.5-coder:7b"
echo "  - Ollama: Embedded Docker service"
echo "  - Port: 3000 (Open WebUI), 11434 (Ollama)"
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

# Function to start services
start_services() {
    echo -e "${YELLOW}Starting services...${NC}"
    echo ""

    # Check if Ollama image exists, if not pull it
    if ! docker image inspect ollama/ollama:latest &> /dev/null; then
        echo -e "${YELLOW}Pulling Ollama image...${NC}"
        docker pull ollama/ollama:latest
    fi

    # Start services
    docker-compose -f docker-compose.server.yaml up -d

    echo ""
    echo -e "${GREEN}Services started successfully!${NC}"
    echo ""
    echo -e "${BLUE}Services:${NC}"
    echo "  - Open WebUI: http://localhost:3000"
    echo "  - Ollama API: http://localhost:11434"
    echo ""
    echo -e "${YELLOW}Next steps:${NC}"
    echo "1. Open http://localhost:3000 in your browser"
    echo "2. Pull Qwen2.5-Coder 7B model:"
    echo "   docker exec -it open-webui-ollama-server ollama pull qwen2.5-coder:7b"
    echo "   (This will download ~4GB, please be patient)"
    echo "3. Test the extensions system"
    echo ""
}

# Function to show logs
show_logs() {
    echo -e "${YELLOW}Showing logs...${NC}"
    echo "Press Ctrl+C to stop viewing logs"
    echo ""
    docker-compose -f docker-compose.server.yaml logs -f
}

# Function to check status
check_status() {
    echo -e "${BLUE}Checking service status...${NC}"
    echo ""
    docker-compose -f docker-compose.server.yaml ps
    echo ""
    echo -e "${BLUE}Checking extensions...${NC}"
    curl -s http://localhost:3000/api/v1/extensions/ | jq '.' 2>/dev/null || echo "Extensions API not available yet"
}

# Function to pull Qwen model
pull_qwen_model() {
    echo -e "${YELLOW}Pulling Qwen2.5-Coder 7B model...${NC}"
    echo "This may take 10-20 minutes depending on your internet connection."
    echo "Model size: ~4GB"
    echo ""
    docker exec -it open-webui-ollama-server ollama pull qwen2.5-coder:7b
    echo -e "${GREEN}Model downloaded successfully!${NC}"
}

# Function to stop services
stop_services() {
    echo -e "${YELLOW}Stopping services...${NC}"
    docker-compose -f docker-compose.server.yaml down
    echo -e "${GREEN}Services stopped.${NC}"
}

# Main menu
while true; do
    echo -e "${BLUE}Choose an option:${NC}"
    echo "1) Start services (7B model + Ollama)"
    echo "2) Show logs"
    echo "3) Check status"
    echo "4) Pull Qwen2.5-Coder 7B model"
    echo "5) Stop services"
    echo "6) Exit"
    echo ""
    read -p "Enter your choice [1-6]: " choice
    echo ""

    case $choice in
        1)
            start_services
            ;;
        2)
            show_logs
            ;;
        3)
            check_status
            ;;
        4)
            pull_qwen_model
            ;;
        5)
            stop_services
            ;;
        6)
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
