#!/bin/bash

# Open WebUI Extensions System - Local Windows Startup Script
# This script starts Open WebUI with extensions system on Windows
# Uses 0.5B model + local Ollama (no Docker)

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}=========================================${NC}"
echo -e "${BLUE}  Open WebUI Extensions - Local Setup${NC}"
echo -e "${BLUE}=========================================${NC}"
echo ""
echo -e "${BLUE}Configuration:${NC}"
echo "  - Model: qwen2.5-coder:0.5b (lightweight)"
echo "  - Ollama: Local installation (Windows)"
echo "  - Port: 3000 (Open WebUI)"
echo "  - Ollama API: http://localhost:11434"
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

# Function to check local Ollama
check_local_ollama() {
    echo -e "${YELLOW}Checking local Ollama installation...${NC}"

    if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
        echo -e "${GREEN}✓ Local Ollama is running${NC}"
        return 0
    else
        echo -e "${RED}✗ Local Ollama is not running${NC}"
        echo ""
        echo -e "${YELLOW}Please install and start Ollama first:${NC}"
        echo ""
        echo "1. Download Ollama for Windows:"
        echo "   https://ollama.com/download"
        echo ""
        echo "2. Install Ollama"
        echo ""
        echo "3. Open a terminal/command prompt and run:"
        echo "   ollama serve"
        echo ""
        echo "4. In another terminal, pull the model:"
        echo "   ollama pull qwen2.5-coder:0.5b"
        echo ""
        echo "5. Then run this script again"
        echo ""
        return 1
    fi
}

# Function to start services
start_services() {
    # Check local Ollama first
    if ! check_local_ollama; then
        echo ""
        read -p "Press Enter when you have started local Ollama..."
        if ! check_local_ollama; then
            echo -e "${RED}Cannot proceed without local Ollama.${NC}"
            return 1
        fi
    fi

    echo ""
    echo -e "${YELLOW}Starting Open WebUI...${NC}"
    echo ""

    # Start service
    echo -e "${YELLOW}Starting Open WebUI service...${NC}"
    docker-compose -f docker-compose.local.yaml up -d

    echo ""
    echo -e "${GREEN}Open WebUI started successfully!${NC}"
    echo ""
    echo -e "${BLUE}Service:${NC}"
    echo "  - Open WebUI: http://localhost:3000"
    echo ""
    echo -e "${YELLOW}Note:${NC} Using local Ollama at http://localhost:11434"
    echo ""
    echo -e "${YELLOW}Next steps:${NC}"
    echo "1. Open http://localhost:3000 in your browser"
    echo "2. Test the extensions system"
    echo ""
}

# Function to show logs
show_logs() {
    echo -e "${YELLOW}Showing logs...${NC}"
    echo "Press Ctrl+C to stop viewing logs"
    echo ""
    docker-compose -f docker-compose.local.yaml logs -f
}

# Function to check status
check_status() {
    echo -e "${BLUE}Checking service status...${NC}"
    echo ""

    # Check local Ollama
    if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
        echo -e "${GREEN}✓ Local Ollama: Running${NC}"
    else
        echo -e "${RED}✗ Local Ollama: Not running${NC}"
    fi

    echo ""

    # Check Open WebUI
    docker-compose -f docker-compose.local.yaml ps

    echo ""
    echo -e "${BLUE}Checking extensions...${NC}"
    curl -s http://localhost:3000/api/v1/extensions/ | jq '.' 2>/dev/null || echo "Extensions API not available yet"
}

# Function to pull Qwen model
pull_qwen_model() {
    if ! check_local_ollama; then
        echo -e "${RED}Please start local Ollama first.${NC}"
        return 1
    fi

    echo -e "${YELLOW}Pulling Qwen2.5-Coder 0.5B model...${NC}"
    echo "This will download ~500MB"
    echo ""
    ollama pull qwen2.5-coder:0.5b
    echo -e "${GREEN}Model downloaded successfully!${NC}"
}

# Function to stop services
stop_services() {
    echo -e "${YELLOW}Stopping Open WebUI...${NC}"
    docker-compose -f docker-compose.local.yaml down
    echo -e "${GREEN}Open WebUI stopped.${NC}"
    echo ""
    echo -e "${YELLOW}Note: Local Ollama is still running (if you started it)${NC}"
}

# Function to check installed models
check_models() {
    if ! check_local_ollama; then
        return 1
    fi

    echo -e "${BLUE}Installed models:${NC}"
    ollama list
}

# Main menu
while true; do
    echo -e "${BLUE}Choose an option:${NC}"
    echo "1) Start Open WebUI (0.5B model + local Ollama)"
    echo "2) Check local Ollama status"
    echo "3) Show logs"
    echo "4) Check status (all services)"
    echo "5) Pull Qwen2.5-Coder 0.5B model"
    echo "6) List installed models"
    echo "7) Stop Open WebUI"
    echo "8) Exit"
    echo ""
    read -p "Enter your choice [1-8]: " choice
    echo ""

    case $choice in
        1)
            start_services
            ;;
        2)
            check_local_ollama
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
            check_models
            ;;
        7)
            stop_services
            ;;
        8)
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
