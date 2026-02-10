# Security Best Practices

## 🔐 Protecting Your NGC API Key

### ❌ NEVER Do This
```bash
# Don't hardcode in files
NGC_API_KEY="nvapi-abc123..."

# Don't commit to Git
git add .env

# Don't share in chat/screenshots
# Don't post publicly
```

### ✅ ALWAYS Do This

#### 1. Use Environment Variables
```bash
# Set in your shell (temporary)
export NGC_API_KEY="your-key-here"

# Or add to ~/.bashrc or ~/.zshrc (permanent)
echo 'export NGC_API_KEY="your-key-here"' >> ~/.bashrc
source ~/.bashrc
```

#### 2. Use .env File (Local Development)
```bash
# Create .env file (already in .gitignore)
echo 'NGC_API_KEY=your-key-here' > .env

# Load it
source .env
```

#### 3. Use Secrets Management (Production)
```bash
# AWS Secrets Manager
aws secretsmanager get-secret-value --secret-id ngc-api-key

# Kubernetes Secrets
kubectl create secret generic ngc-api-key --from-literal=key=your-key

# HashiCorp Vault
vault kv get secret/ngc-api-key
```

## 🚨 If You Accidentally Exposed Your Key

### Immediate Steps:
1. **Revoke the key immediately**
   - Go to: https://ngc.nvidia.com/setup/api-key
   - Delete the exposed key

2. **Generate a new key**
   - Create a new API key
   - Store it securely

3. **Update your systems**
   - Update environment variables
   - Restart services with new key

4. **Monitor for abuse**
   - Check NGC usage logs
   - Look for unexpected activity

## 🔒 General Security Practices

### For Development
- Use `.env` files (never commit them)
- Use environment variables
- Rotate keys regularly
- Use different keys for dev/prod

### For Production
- Use secrets management systems
- Encrypt secrets at rest
- Use IAM roles when possible
- Audit key usage regularly
- Set up alerts for unusual activity

### For Team Collaboration
- Never share keys in chat/email
- Use secrets management tools
- Each team member gets their own key
- Revoke keys when people leave

## 📋 Security Checklist

- [ ] NGC API key stored in environment variable
- [ ] .env file in .gitignore
- [ ] No keys in source code
- [ ] No keys in Git history
- [ ] Keys rotated regularly
- [ ] Monitoring set up
- [ ] Team trained on security practices

## 🛡️ Additional Security Measures

### 1. Network Security
- Run on private networks
- Use VPN for remote access
- Firewall rules in place
- TLS/SSL for all connections

### 2. Access Control
- Principle of least privilege
- Role-based access control
- Multi-factor authentication
- Regular access reviews

### 3. Monitoring & Logging
- Log all API access
- Monitor for anomalies
- Set up alerts
- Regular security audits

### 4. Data Protection
- Encrypt data at rest
- Encrypt data in transit
- Regular backups
- Secure deletion procedures

## 📞 Resources

- **NVIDIA NGC Security**: https://docs.nvidia.com/ngc/ngc-security/
- **API Key Management**: https://ngc.nvidia.com/setup/api-key
- **Security Best Practices**: https://docs.nvidia.com/ngc/

---

**Remember**: Your API key is like a password. Treat it with the same level of security!
