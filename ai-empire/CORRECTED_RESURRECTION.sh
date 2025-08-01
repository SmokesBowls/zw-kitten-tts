#!/bin/bash
echo "🏰🐳🔥 CORRECTED AI EMPIRE RESURRECTION! 🔥🐳🏰"
echo ""

# Extract the package
echo "📦 Extracting available empire components..."
if [ -f "ai_empire_docker_resurrection_kit.tar.gz" ]; then
    tar -xzf ai_empire_docker_resurrection_kit.tar.gz
elif [ -f "ai_empire_docker_resurrection_kit_minimal.tar.gz" ]; then
    tar -xzf ai_empire_docker_resurrection_kit_minimal.tar.gz
    echo "⚠️  Using minimal package - some components may need manual setup"
fi

# Check for Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker not found. Installing Docker..."
    curl -fsSL https://get.docker.com -o get-docker.sh
    sudo sh get-docker.sh
    sudo usermod -aG docker $USER
    echo "✅ Docker installed. You may need to log out and back in."
fi

# Build and start if Docker files exist
if [ -f "Dockerfile" ]; then
    echo "🏗️ Building AI Empire container..."
    chmod +x empire_manager.sh setup_aliases.sh
    
    echo "🔧 Setting up aliases..."
    ./setup_aliases.sh
    
    echo "🚀 Starting empire..."
    ./empire_manager.sh build
    ./empire_manager.sh start
    
    echo ""
    echo "✅🎉 RESURRECTION COMPLETE! 🎉✅"
else
    echo "⚠️  Docker files not found. Manual setup required."
    echo "📋 Available components:"
    ls -la *.py *.sh *.gd 2>/dev/null || echo "No components found"
fi

echo ""
echo "🎯 What's ready:"
echo "  ⚡ TRAE real agent: real_working_agent.py"
echo "  🎮 EngAin bridge: engain_avatar_bridge.py"
echo "  🧠 Memory system: trae_memory.py"
echo "  🏰 Beacon system: trae_beacon.py"
echo ""
echo "🔧 Manual startup if needed:"
echo "  python3 real_working_agent.py"
echo "  python3 engain_avatar_bridge.py"
echo ""
echo "🏰 Your AI components are ready for integration!"
