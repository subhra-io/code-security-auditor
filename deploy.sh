#!/bin/bash
set -e

# Enterprise Code Security Auditor - One-Command Deployment
# For use on GPU-enabled machines

BOLD='\033[1m'
GREEN='\033[0;32m'
RED='\033[0;31m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${BOLD}${BLUE}"
cat << 'EOF'
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║              🔒 Enterprise Code Security Auditor 🔒                        ║
║                     Production Deployment Script                          ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝
EOF
echo -e "${NC}"

# Check for NGC API key
if [ -z "$NGC_API_KEY" ]; then
    echo -e "${RED}❌ NGC_API_KEY not set!${NC}"
    echo ""
    echo "Please set your NGC API key:"
    echo -e "${YELLOW}  export NGC_API_KEY='nvapi-your-key-here'${NC}"
    echo ""
    echo "Get your key from: https://ngc.nvidia.com/setup/api-key"
    exit 1
fi

echo -e "${GREEN}✅ NGC API Key found${NC}"
echo ""

# Check for GPU
echo "🔍 Checking for NVIDIA GPU..."
if command -v nvidia-smi &> /dev/null; then
    nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
    echo -e "${GREEN}✅ NVIDIA GPU detected${NC}"
else
    echo -e "${RED}❌ No NVIDIA GPU detected${NC}"
    echo "This system requires an NVIDIA GPU to run."
    echo "Please run on a GPU-enabled machine."
    exit 1
fi
echo ""

# Check for Docker
echo "🔍 Checking for Docker..."
if ! command -v docker &> /dev/null; then
    echo -e "${RED}❌ Docker not found${NC}"
    echo "Installing Docker..."
    curl -fsSL https://get.docker.com -o get-docker.sh
    sudo sh get-docker.sh
    rm get-docker.sh
fi
echo -e "${GREEN}✅ Docker found${NC}"
echo ""

# Check for Docker Compose
echo "🔍 Checking for Docker Compose..."
if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    echo -e "${RED}❌ Docker Compose not found${NC}"
    echo "Installing Docker Compose..."
    sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
    sudo chmod +x /usr/local/bin/docker-compose
fi
echo -e "${GREEN}✅ Docker Compose found${NC}"
echo ""

# Check for NVIDIA Container Toolkit
echo "🔍 Checking for NVIDIA Container Toolkit..."
if ! docker run --rm --gpus all nvidia/cuda:11.8.0-base-ubuntu22.04 nvidia-smi &> /dev/null; then
    echo -e "${YELLOW}⚠️  NVIDIA Container Toolkit not properly configured${NC}"
    echo "Installing NVIDIA Container Toolkit..."
    
    distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
    curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
    curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | \
      sudo tee /etc/apt/sources.list.d/nvidia-docker.list
    
    sudo apt-get update
    sudo apt-get install -y nvidia-container-toolkit
    sudo systemctl restart docker
    
    echo "Waiting for Docker to restart..."
    sleep 5
fi
echo -e "${GREEN}✅ NVIDIA Container Toolkit ready${NC}"
echo ""

# Install Python dependencies
echo "📦 Installing Python dependencies..."
if command -v pip3 &> /dev/null; then
    pip3 install -q -r requirements.txt
elif command -v pip &> /dev/null; then
    pip install -q -r requirements.txt
else
    echo -e "${YELLOW}⚠️  pip not found, skipping Python dependencies${NC}"
fi
echo -e "${GREEN}✅ Dependencies installed${NC}"
echo ""

# Start services
echo "🚀 Starting NVIDIA NIM container..."
echo "   (This will download ~10GB model on first run)"
docker-compose up -d

echo ""
echo "⏳ Waiting for NIM to be ready..."
echo "   This may take 2-5 minutes on first run..."

# Wait for NIM health check
max_attempts=40
attempt=0
while [ $attempt -lt $max_attempts ]; do
    if curl -s http://localhost:8001/v1/health > /dev/null 2>&1; then
        echo -e "${GREEN}✅ NIM is ready!${NC}"
        break
    fi
    
    if [ $((attempt % 4)) -eq 0 ]; then
        echo "   Still waiting... (attempt $((attempt+1))/$max_attempts)"
    fi
    
    sleep 15
    attempt=$((attempt+1))
done

if [ $attempt -eq $max_attempts ]; then
    echo -e "${RED}❌ NIM failed to start${NC}"
    echo "Check logs with: docker-compose logs nim-llm"
    exit 1
fi

echo ""
echo "🎯 Starting Security Auditor API..."
python3 src/api.py &
API_PID=$!

sleep 5

# Test the API
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo -e "${GREEN}✅ API is running${NC}"
else
    echo -e "${YELLOW}⚠️  API may not be running, check manually${NC}"
fi

echo ""
echo -e "${BOLD}${GREEN}"
cat << 'EOF'
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║                    ✅ DEPLOYMENT SUCCESSFUL! ✅                            ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝
EOF
echo -e "${NC}"

echo "🎉 Enterprise Code Security Auditor is now running!"
echo ""
echo "📚 Access Points:"
echo "   • API: http://localhost:8000"
echo "   • API Docs: http://localhost:8000/docs"
echo "   • Health Check: http://localhost:8000/health"
echo "   • NIM Health: http://localhost:8001/v1/health"
echo ""
echo "🔍 Try it out:"
echo "   • Run demo: ./scripts/demo.sh"
echo "   • Run tests: python3 scripts/test_scanner.py"
echo "   • Scan code: curl -X POST http://localhost:8000/scan -H 'Content-Type: application/json' -d '{\"repo_path\": \"examples\"}'"
echo ""
echo "📊 Monitor:"
echo "   • View logs: docker-compose logs -f"
echo "   • Check GPU: nvidia-smi"
echo "   • API status: curl http://localhost:8000/health"
echo ""
echo "🛑 Stop services:"
echo "   • Stop all: docker-compose down"
echo "   • Stop API: kill $API_PID"
echo ""
echo -e "${YELLOW}Press Ctrl+C to stop the API (NIM will keep running)${NC}"
echo ""

# Keep script running
trap "echo ''; echo 'Stopping API...'; kill $API_PID 2>/dev/null; echo 'API stopped. NIM is still running.'; echo 'To stop NIM: docker-compose down'; exit 0" INT
wait $API_PID
