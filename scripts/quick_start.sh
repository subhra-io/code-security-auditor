#!/bin/bash

echo "🔒 Enterprise Code Security Auditor - Quick Start"
echo "=================================================="
echo ""

# Check for NGC API key
if [ -z "$NGC_API_KEY" ]; then
    echo "❌ NGC_API_KEY not set!"
    echo "Please set your NGC API key:"
    echo "  export NGC_API_KEY='your_key_here'"
    echo ""
    echo "Get your key from: https://ngc.nvidia.com/setup/api-key"
    exit 1
fi

echo "✅ NGC API Key found"
echo ""

# Check for Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker not found. Please install Docker first."
    exit 1
fi

echo "✅ Docker found"
echo ""

# Check for NVIDIA GPU
if ! command -v nvidia-smi &> /dev/null; then
    echo "⚠️  nvidia-smi not found. Make sure NVIDIA drivers are installed."
fi

echo "🚀 Starting NVIDIA NIM container..."
docker-compose up -d

echo ""
echo "⏳ Waiting for NIM to be ready (this may take a few minutes)..."
sleep 30

# Wait for health check
max_attempts=20
attempt=0
while [ $attempt -lt $max_attempts ]; do
    if curl -s http://localhost:8001/v1/health > /dev/null 2>&1; then
        echo "✅ NIM is ready!"
        break
    fi
    echo "   Still waiting... (attempt $((attempt+1))/$max_attempts)"
    sleep 15
    attempt=$((attempt+1))
done

if [ $attempt -eq $max_attempts ]; then
    echo "❌ NIM failed to start. Check logs with: docker-compose logs"
    exit 1
fi

echo ""
echo "📦 Installing Python dependencies..."
pip install -r requirements.txt

echo ""
echo "🎯 Starting Security Auditor API..."
python src/api.py &
API_PID=$!

sleep 5

echo ""
echo "✅ Setup complete!"
echo ""
echo "📚 API Documentation: http://localhost:8000/docs"
echo "🔍 Try scanning the example vulnerable code:"
echo ""
echo "  curl -X POST http://localhost:8000/scan \\"
echo "    -H 'Content-Type: application/json' \\"
echo "    -d '{\"repo_path\": \"examples\", \"deep_analysis\": true}'"
echo ""
echo "Press Ctrl+C to stop all services"
echo ""

# Wait for interrupt
trap "echo ''; echo 'Stopping services...'; kill $API_PID; docker-compose down; exit 0" INT
wait $API_PID
