# 🚀 Deploy Now - Quick Guide

## You Have NVIDIA Account - Here's Your Path to Production

### Step 1: Get NGC API Key (5 minutes)
```
1. Go to: https://ngc.nvidia.com/setup/api-key
2. Sign in with your NVIDIA account
3. Click "Generate API Key"
4. Copy the key (starts with "nvapi-")
```

### Step 2: Choose Where to Deploy (5 minutes)

#### Option A: Lambda Labs (Recommended - Best Value)
- Cost: $0.50/hour (RTX 6000)
- Sign up: https://lambdalabs.com/
- Launch: RTX 6000 instance with Ubuntu
- SSH: `ssh ubuntu@your-instance-ip`

#### Option B: AWS
- Cost: $1.00/hour (g5.xlarge with A10G)
- Launch: EC2 g5.xlarge with Ubuntu 22.04 Deep Learning AMI
- SSH: `ssh -i your-key.pem ubuntu@your-instance-ip`

#### Option C: NVIDIA AI Workbench
- Cost: Free tier available
- Download: https://www.nvidia.com/en-us/deep-learning-ai/solutions/data-science/workbench/
- Install and open terminal

### Step 3: Deploy (10-15 minutes first time)

```bash
# 1. Clone repo
git clone <your-repo-url>
cd code-security-auditor

# 2. Set NGC API key
export NGC_API_KEY="nvapi-your-key-here"

# 3. Deploy!
./deploy.sh
```

That's it! The script handles everything automatically.

### Step 4: Test It (2 minutes)

```bash
# Run interactive demo
./scripts/demo.sh

# Or test API directly
curl -X POST http://localhost:8000/scan \
  -H "Content-Type: application/json" \
  -d '{"repo_path": "examples", "deep_analysis": true}'
```

## What You'll See

```
✅ NGC API Key found
✅ NVIDIA GPU detected
✅ Docker found
✅ NVIDIA Container Toolkit ready
✅ Dependencies installed
🚀 Starting NVIDIA NIM container...
⏳ Waiting for NIM to be ready...
✅ NIM is ready!
✅ API is running

🎉 DEPLOYMENT SUCCESSFUL!

API: http://localhost:8000
Docs: http://localhost:8000/docs
```

## Quick Commands

```bash
# Health check
curl http://localhost:8000/health

# Scan code
curl -X POST http://localhost:8000/scan \
  -H "Content-Type: application/json" \
  -d '{"repo_path": "/path/to/code"}'

# View logs
docker-compose logs -f

# Check GPU
nvidia-smi

# Stop services
docker-compose down
```

## Costs

| Provider | Instance | GPU | Cost/Hour | Cost/Month (24/7) |
|----------|----------|-----|-----------|-------------------|
| Lambda Labs | RTX 6000 | 24GB | $0.50 | $360 |
| AWS | g5.xlarge | A10G 24GB | $1.00 | $720 |
| GCP | n1-standard-4 + T4 | T4 16GB | $0.80 | $576 |
| Lambda Labs | A100 | 40GB | $1.10 | $792 |

**Tip**: Use spot instances for 50-70% discount!

## Troubleshooting

### "NGC_API_KEY not set"
```bash
export NGC_API_KEY="nvapi-your-actual-key"
```

### "No GPU detected"
```bash
nvidia-smi  # Should show your GPU
```

### "NIM failed to start"
```bash
docker-compose logs nim-llm  # Check logs
```

### "Out of memory"
- Use instance with more GPU memory
- Or reduce batch size in `config/nim-config.env`

## Next Steps After Deployment

1. ✅ Run demo: `./scripts/demo.sh`
2. ✅ Scan your code
3. ✅ Create demo video
4. ✅ Reach out to customers
5. ✅ Launch your product!

## Support

- **Full Guide**: [NVIDIA_DEPLOYMENT.md](NVIDIA_DEPLOYMENT.md)
- **Setup Help**: [SETUP_GUIDE.md](SETUP_GUIDE.md)
- **Quick Ref**: [QUICK_REFERENCE.md](QUICK_REFERENCE.md)
- **Start Here**: [START_HERE.md](START_HERE.md)

---

**Ready?** Get your NGC key and run `./deploy.sh` on any GPU machine! 🚀
