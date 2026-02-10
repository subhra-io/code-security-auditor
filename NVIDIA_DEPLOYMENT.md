# NVIDIA Deployment Guide

## 🎯 You Have an NVIDIA Account - Here's How to Deploy

Since you have an NVIDIA account, you have several options to run this on production infrastructure.

## Option 1: NVIDIA AI Workbench (Easiest)

NVIDIA AI Workbench provides a free development environment with GPU access.

### Setup Steps

1. **Install AI Workbench**
   ```bash
   # Download from: https://www.nvidia.com/en-us/deep-learning-ai/solutions/data-science/workbench/
   ```

2. **Get Your NGC API Key**
   - Go to: https://ngc.nvidia.com/setup/api-key
   - Click "Generate API Key"
   - Copy the key (starts with `nvapi-`)

3. **Clone and Deploy**
   ```bash
   # In AI Workbench terminal
   git clone <your-repo>
   cd code-security-auditor
   
   export NGC_API_KEY="nvapi-your-key-here"
   ./deploy.sh
   ```

## Option 2: NVIDIA Cloud (NGC)

Use NVIDIA's cloud infrastructure directly.

### Setup Steps

1. **Access NGC**
   - Go to: https://ngc.nvidia.com/
   - Sign in with your account

2. **Launch Instance**
   - Navigate to "Catalog" → "Containers"
   - Search for "NIM"
   - Launch instance with GPU

3. **Deploy Application**
   ```bash
   # SSH into your instance
   git clone <your-repo>
   cd code-security-auditor
   
   export NGC_API_KEY="nvapi-your-key-here"
   ./deploy.sh
   ```

## Option 3: Cloud GPU with NGC

Use any cloud provider with your NGC credentials.

### AWS Setup

```bash
# Launch g5.xlarge or g5.2xlarge instance
# Use Ubuntu 22.04 Deep Learning AMI

# SSH into instance
ssh -i your-key.pem ubuntu@your-instance-ip

# Clone repo
git clone <your-repo>
cd code-security-auditor

# Set NGC API key
export NGC_API_KEY="nvapi-your-key-here"

# Deploy
./deploy.sh
```

### Lambda Labs Setup

```bash
# Launch instance with RTX 6000 or A100
# SSH into instance
ssh ubuntu@your-instance-ip

# Clone repo
git clone <your-repo>
cd code-security-auditor

# Set NGC API key
export NGC_API_KEY="nvapi-your-key-here"

# Deploy
./deploy.sh
```

### GCP Setup

```bash
# Launch n1-standard-4 with NVIDIA T4
# Use Deep Learning VM image

# SSH into instance
gcloud compute ssh your-instance-name

# Clone repo
git clone <your-repo>
cd code-security-auditor

# Set NGC API key
export NGC_API_KEY="nvapi-your-key-here"

# Deploy
./deploy.sh
```

## Option 4: Local GPU Machine

If you have a local machine with NVIDIA GPU:

### Requirements
- NVIDIA GPU with 16GB+ VRAM (RTX 3090, 4090, A100, etc.)
- Ubuntu 20.04+ or similar Linux
- NVIDIA drivers installed

### Setup Steps

```bash
# 1. Clone repo
git clone <your-repo>
cd code-security-auditor

# 2. Set NGC API key
export NGC_API_KEY="nvapi-your-key-here"

# 3. Run deployment
./deploy.sh
```

The script will automatically:
- Check for GPU
- Install Docker if needed
- Install NVIDIA Container Toolkit
- Download and start NIM container
- Start the API server

## 🚀 One-Command Deployment

On any GPU-enabled Linux machine:

```bash
export NGC_API_KEY="nvapi-your-key-here"
./deploy.sh
```

That's it! The script handles everything.

## 📊 What Happens During Deployment

1. **Validation** (30 seconds)
   - Checks for GPU
   - Verifies Docker installation
   - Confirms NVIDIA Container Toolkit

2. **NIM Download** (5-10 minutes first time)
   - Downloads ~10GB Llama 3.1 8B model
   - Cached for future runs

3. **Service Startup** (2-3 minutes)
   - Starts NIM container
   - Waits for model to load
   - Starts API server

4. **Ready!**
   - API available at http://localhost:8000
   - NIM available at http://localhost:8001

## 🧪 Testing After Deployment

### Quick Test
```bash
# Run the demo
./scripts/demo.sh
```

### API Test
```bash
# Health check
curl http://localhost:8000/health

# Scan example code
curl -X POST http://localhost:8000/scan \
  -H "Content-Type: application/json" \
  -d '{"repo_path": "examples", "deep_analysis": true}'
```

### Full Test Suite
```bash
python3 scripts/test_scanner.py
```

## 📈 Monitoring

### Check Services
```bash
# View all logs
docker-compose logs -f

# View NIM logs only
docker-compose logs -f nim-llm

# Check GPU usage
nvidia-smi

# Watch GPU usage
watch -n 1 nvidia-smi
```

### Check API Status
```bash
# Health check
curl http://localhost:8000/health

# Statistics
curl http://localhost:8000/stats

# API documentation
open http://localhost:8000/docs
```

## 🛑 Managing Services

### Stop Services
```bash
# Stop everything
docker-compose down

# Stop API only (keep NIM running)
pkill -f "python3 src/api.py"

# Restart NIM
docker-compose restart nim-llm
```

### Start Services
```bash
# Start everything
docker-compose up -d

# Start API only
python3 src/api.py &
```

## 💰 Cost Estimates

### Cloud GPU Costs
- **Lambda Labs RTX 6000**: $0.50/hour
- **AWS g5.xlarge (A10G)**: $1.00/hour
- **GCP n1-standard-4 + T4**: $0.80/hour
- **Lambda Labs A100**: $1.10/hour

### Monthly Costs (24/7)
- **Development**: ~$360/month (Lambda RTX 6000)
- **Production**: ~$720/month (AWS g5.xlarge)
- **Enterprise**: ~$1,080/month (Lambda A100)

### Cost Optimization
- Use spot instances (50-70% discount)
- Auto-shutdown during off-hours
- Scale horizontally with load balancer

## 🔧 Troubleshooting

### "NGC_API_KEY not set"
```bash
export NGC_API_KEY="nvapi-your-key-here"
```

### "No NVIDIA GPU detected"
```bash
# Check GPU
nvidia-smi

# If not working, install drivers
sudo apt-get update
sudo apt-get install -y nvidia-driver-535
sudo reboot
```

### "NIM failed to start"
```bash
# Check logs
docker-compose logs nim-llm

# Check GPU memory
nvidia-smi

# Restart NIM
docker-compose restart nim-llm
```

### "Out of memory"
```bash
# Check GPU memory
nvidia-smi

# Reduce batch size in config/nim-config.env
BATCH_SIZE=4

# Restart
docker-compose restart nim-llm
```

## 🎯 Next Steps After Deployment

1. **Run the demo**
   ```bash
   ./scripts/demo.sh
   ```

2. **Scan your own code**
   ```bash
   curl -X POST http://localhost:8000/scan \
     -H "Content-Type: application/json" \
     -d '{"repo_path": "/path/to/your/repo"}'
   ```

3. **Integrate with CI/CD**
   - See [DEPLOYMENT.md](DEPLOYMENT.md) for examples

4. **Set up monitoring**
   - Prometheus metrics at `/metrics`
   - Grafana dashboards available

5. **Scale for production**
   - Add load balancer
   - Deploy multiple instances
   - Set up auto-scaling

## 📞 Support

- **Documentation**: Check all .md files
- **Issues**: Open GitHub issue
- **NGC Support**: https://ngc.nvidia.com/support
- **Enterprise**: Contact sales@security-auditor.ai

## 🎉 Success Checklist

- [ ] NGC API key obtained
- [ ] GPU machine provisioned
- [ ] Deployment script executed
- [ ] Services running
- [ ] Demo completed
- [ ] API tested
- [ ] Ready for production!

---

**Quick Start**: `export NGC_API_KEY="your-key" && ./deploy.sh`

**Questions?** Check [START_HERE.md](START_HERE.md) or [QUICK_REFERENCE.md](QUICK_REFERENCE.md)
