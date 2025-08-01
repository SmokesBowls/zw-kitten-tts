#!/bin/bash
echo "🏰🚀 AI EMPIRE LAUNCHER 🚀🏰"

if command -v docker &> /dev/null && command -v docker-compose &> /dev/null; then
    echo "🐳 Docker detected - launching containerized empire..."
    echo "📁 Using docker-compose.yml from docker/ directory..."
    
    # Clean environment
    docker-compose -f docker/docker-compose.yml down --remove-orphans
    docker system prune -af
    
    # Build and launch
    docker-compose -f docker/docker-compose.yml up --build -d
else
    echo "🐍 Docker not found - running in local Python mode..."
    echo "⚠️ Note: Some services might not work without Docker"
    python3 -m services.ClutterBot &
    python3 -m services.MrLore &
    python3 -m services.CouncilOf5 &
    python3 -m services.ZWTransformer &
    python3 -m services.EngAinBridge &
    wait
fi
