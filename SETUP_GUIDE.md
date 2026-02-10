# Complete Setup Guide

## ✅ What Just Worked (Local Demo)

The **pattern-based scanner** is working perfectly on your Mac! It successfully:
- Detected 4 vulnerabilities in the example code
- Identified critical issues (hardcoded secrets)
- Found high-severity issues (path traversal)
- Spotted weak cryptography

## 🎯 What You Need for Full System

To run the complete system with AI-powered analysis, you need:

### Hardware Requirements
- **NVIDIA GPU** with 16GB+ VRAM
  - Recommended: A100, H100, L40S, RTX 4090, or RTX 6000
  - Minimum: RTX 3090 or A10
- **System RAM**: 32GB+
- **Storage**: 100GB+ for model cache

### Software Requirements
- **Linux** (Ubuntu 20.04+ or similar)
- **Docker** 20.10+
- **Docker Compose** 2.0+
- **NVIDIA Container Toolkit**
- **Python** 3.9+

### Cloud Options (If You Don't Have GPU)

#### Option 1: AWS EC2
```bash
# Launch g5.xlarge or g5.2xlarge instance
# Ubuntu 22.04 Deep Learning AMI
# Comes with NVIDIA drivers pre-installed

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Install NVIDIA Container Toolkit
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | \
  sudo tee /etc/apt/sources.list.d/nvidia-docker.list
sudo apt-get update
sudo apt-get install -y nvidia-container-toolkit
sudo systemctl restart docker
```

#### Option 2: Google Cloud Platform
```bash
# Launch n1-standard-4 with 1x NVIDIA T4
# Use Deep Learning VM image

# Docker and NVIDIA toolkit come pre-installed
# Just verify:
nvidia-smi
docker run --rm --gpus all nvidia/cuda:11.8.0-base-ubuntu22.04 nvidia-smi
```

#### Option 3: Lambda Labs
```bash
# Most cost-effective for GPU compute
# Launch instance with A100 or RTX 6000
# Ubuntu with NVIDIA drivers pre-installed

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# NVIDIA Container Toolkit
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | \
  sudo tee /etc/apt/sources.list.d/nvidia-docker.list
sudo apt-get update
sudo apt-get install -y nvidia-container-toolkit
sudo systemctl restart docker
```

## 🚀 Full Setup Steps (Once You Have GPU)

### Step 1: Get NGC API Key
1. Go to https://ngc.nvidia.com/setup/api-key
2. Sign up (free)
3. Generate API key
4. Save it securely

### Step 2: Clone & Setup
```bash
# Clone your repo
git clone <your-repo>
cd code-security-auditor

# Set NGC API key
export NGC_API_KEY="your_key_here"

# Make scripts executable
chmod +x scripts/*.sh
```

### Step 3: Run Quick Start
```bash
./scripts/quick_start.sh
```

This will:
1. Start NVIDIA NIM container (downloads ~10GB model)
2. Wait for NIM to be ready (2-3 minutes)
3. Install Python dependencies
4. Start the API server
5. Run a test scan

### Step 4: Try the Demo
```bash
./scripts/demo.sh
```

This shows:
- Vulnerability scanning
- AI-powered analysis
- Learning system
- Statistics and trends

## 📊 Cost Estimates

### Cloud GPU Costs (per hour)
- **AWS g5.xlarge** (A10G): ~$1.00/hr
- **AWS g5.2xlarge** (A10G): ~$1.50/hr
- **GCP n1-standard-4 + T4**: ~$0.80/hr
- **Lambda Labs A100**: ~$1.10/hr
- **Lambda Labs RTX 6000**: ~$0.50/hr

### Monthly Costs (24/7 operation)
- **Development**: ~$360/month (Lambda RTX 6000)
- **Production**: ~$720/month (AWS g5.xlarge)
- **Enterprise**: ~$1,080/month (Lambda A100)

### Cost Optimization
- Use spot instances (50-70% discount)
- Auto-shutdown during off-hours
- Scale horizontally with load balancer
- Use smaller models for dev/test

## 🧪 What You Can Do Now (Without GPU)

### 1. Test the Scanner
```bash
cd code-security-auditor
python3 scripts/local_demo.py
```

### 2. Scan Your Own Code
```python
from src.scanner import CodeScanner

scanner = CodeScanner()
vulnerabilities = scanner.scan_file('your_file.py')

for vuln in vulnerabilities:
    print(f"{vuln.type}: {vuln.description}")
    print(f"Line {vuln.line_number}: {vuln.severity}")
```

### 3. Add Custom Rules
Edit `rules/security_patterns.json`:
```json
{
  "my_custom_rule": {
    "severity": "high",
    "patterns": ["dangerous_function\\("],
    "description": "Use of dangerous function",
    "languages": ["python"]
  }
}
```

### 4. Test API Structure
```bash
# Install dependencies
pip3 install -r requirements.txt

# The API will start but AI analysis won't work without NIM
# You can still test the endpoints and structure
python3 src/api.py
```

### 5. Prepare for Production
- Review [DEPLOYMENT.md](DEPLOYMENT.md)
- Plan your infrastructure
- Set up monitoring
- Configure CI/CD

## 🎯 Recommended Path Forward

### Option A: Quick Test (Recommended)
1. **Rent GPU for 1 hour** (~$1)
   - Lambda Labs RTX 6000 or AWS g5.xlarge
2. **Run full demo**
   - See AI analysis in action
   - Test all features
   - Validate the product
3. **Decide on next steps**

### Option B: Development Setup
1. **Rent GPU instance** (~$360/month)
   - Lambda Labs RTX 6000 (best value)
2. **Set up development environment**
   - Run 24/7 for testing
   - Iterate on features
   - Build pilot customers
3. **Scale when ready**

### Option C: Production Deployment
1. **Set up production infrastructure**
   - AWS/GCP with auto-scaling
   - Load balancer + multiple GPUs
   - Monitoring and alerts
2. **Deploy for customers**
   - On-premises or cloud
   - Custom configurations
   - Enterprise support

## 📞 Next Steps

### This Week
1. ✅ Test local scanner (Done!)
2. ⬜ Rent GPU for 1-hour test
3. ⬜ Run full demo with AI
4. ⬜ Create demo video
5. ⬜ Build pitch deck

### This Month
1. ⬜ Set up development GPU
2. ⬜ Test with real codebases
3. ⬜ Reach out to pilot customers
4. ⬜ Implement feedback
5. ⬜ Build landing page

### This Quarter
1. ⬜ Close 3 pilot customers
2. ⬜ Set up production infrastructure
3. ⬜ Build web dashboard
4. ⬜ Hire first sales person

## 🆘 Troubleshooting

### "No GPU detected"
- You're on Mac/Windows without NVIDIA GPU
- Use cloud GPU instance (see options above)
- Or use local scanner only (pattern-based)

### "Docker not working"
```bash
# Verify Docker
docker --version
docker ps

# Test Docker
docker run hello-world
```

### "NVIDIA Container Toolkit not installed"
```bash
# Install on Ubuntu
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | \
  sudo tee /etc/apt/sources.list.d/nvidia-docker.list
sudo apt-get update
sudo apt-get install -y nvidia-container-toolkit
sudo systemctl restart docker
```

### "Out of memory"
- Reduce batch size in config
- Use smaller model
- Increase GPU memory

## 💡 Tips

1. **Start Small**: Test with 1-hour GPU rental first
2. **Use Spot Instances**: Save 50-70% on cloud costs
3. **Monitor Usage**: Set up billing alerts
4. **Scale Gradually**: Start with one GPU, scale as needed
5. **Document Everything**: Keep notes for customers

## 📚 Resources

- **NVIDIA NIM Docs**: https://docs.nvidia.com/nim/
- **NGC Catalog**: https://ngc.nvidia.com/catalog
- **Lambda Labs**: https://lambdalabs.com/
- **AWS EC2 GPU**: https://aws.amazon.com/ec2/instance-types/g5/
- **GCP GPU**: https://cloud.google.com/compute/docs/gpus

---

**Current Status**: ✅ Scanner working locally on Mac  
**Next Step**: Rent GPU for 1-hour test (~$1)  
**Goal**: Full demo with AI analysis  

**Questions?** Check [START_HERE.md](START_HERE.md) or [QUICK_REFERENCE.md](QUICK_REFERENCE.md)
