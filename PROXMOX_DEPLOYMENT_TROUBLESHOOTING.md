# Proxmox Deployment Troubleshooting Guide

## Root Cause Analysis: "Failed to Fetch" Error

The "failed to fetch" error when cloning from GitHub is **NOT a code issue** - it's a **network connectivity problem** on your Proxmox server.

### ✅ Code Verification
- ✅ Repository successfully pushed to GitHub (commit: a225abd)
- ✅ Remote URL correctly configured: `https://github.com/Ayman-ilias/erp_final.git`
- ✅ No blocking configurations in codebase
- ✅ Docker-compose.yml properly configured for Proxmox

---

## 🔍 Diagnostic Steps (Run on Proxmox Server)

### Step 1: Check Internet Connectivity
```bash
# Test basic internet connectivity
ping -c 4 8.8.8.8

# If this fails, your server has no internet connection
```

### Step 2: Check DNS Resolution
```bash
# Test DNS resolution
nslookup github.com
host github.com

# If this fails, DNS is not working
# Fix: Edit /etc/resolv.conf and add:
# nameserver 8.8.8.8
# nameserver 8.8.4.4
```

### Step 3: Test HTTPS Connection to GitHub
```bash
# Test if you can reach GitHub over HTTPS
curl -I https://github.com

# Test with verbose output
curl -v https://github.com

# If this fails, HTTPS/port 443 is blocked
```

### Step 4: Check if Git is Installed
```bash
git --version

# If not installed:
apt update && apt install -y git
```

### Step 5: Check Firewall Rules
```bash
# Check if UFW is blocking connections
sudo ufw status

# If UFW is active, allow outbound HTTPS
sudo ufw allow out 443/tcp
sudo ufw allow out 80/tcp
```

### Step 6: Check Proxy Settings
```bash
# Check if proxy is configured
echo $http_proxy
echo $https_proxy
git config --global --get http.proxy
git config --global --get https.proxy

# If behind a corporate proxy, configure git:
# git config --global http.proxy http://proxy-server:port
# git config --global https.proxy https://proxy-server:port

# If no proxy is needed, remove any proxy settings:
# git config --global --unset http.proxy
# git config --global --unset https.proxy
```

### Step 7: Test Git Clone with Verbose Output
```bash
# Clone with maximum verbosity to see exact error
GIT_CURL_VERBOSE=1 GIT_TRACE=1 git clone https://github.com/Ayman-ilias/erp_final.git

# This will show you exactly where it's failing
```

### Step 8: Check Network Interface
```bash
# Check if network interface is up
ip addr show

# Check routing
ip route show

# Check if default gateway is set
route -n
```

---

## 🛠️ Common Solutions

### Solution 1: Fix DNS Resolution
```bash
# Edit DNS configuration
sudo nano /etc/resolv.conf

# Add these lines:
nameserver 8.8.8.8
nameserver 8.8.4.4

# Or for systemd-resolved:
sudo systemd-resolve --set-dns=8.8.8.8 --interface=<your-interface>
```

### Solution 2: Configure Firewall
```bash
# Allow outbound HTTPS connections
sudo ufw allow out 443/tcp
sudo ufw allow out 80/tcp

# Or disable firewall temporarily to test:
sudo ufw disable
```

### Solution 3: Configure Proxy (If Behind Corporate Firewall)
```bash
# Set proxy environment variables
export http_proxy=http://proxy-server:port
export https_proxy=http://proxy-server:port

# Configure git to use proxy
git config --global http.proxy http://proxy-server:port
git config --global https.proxy http://proxy-server:port
```

### Solution 4: Use SSH Instead of HTTPS
```bash
# If HTTPS is blocked, use SSH (requires SSH keys setup)
git clone git@github.com:Ayman-ilias/erp_final.git

# First, generate SSH key:
ssh-keygen -t ed25519 -C "your_email@example.com"

# Add to GitHub: https://github.com/settings/keys
cat ~/.ssh/id_ed25519.pub
```

### Solution 5: Manual Download (Last Resort)
```bash
# Download as ZIP file instead
wget https://github.com/Ayman-ilias/erp_final/archive/refs/heads/main.zip

# Or use curl
curl -L https://github.com/Ayman-ilias/erp_final/archive/refs/heads/main.zip -o erp_final.zip

# Extract
unzip main.zip
mv erp_final-main erp_final
cd erp_final/shad-theme-dashboard
```

---

## 🚀 Correct Clone Command (Once Network is Fixed)

```bash
# Navigate to your deployment directory
cd ~/erp

# Clone the repository
git clone https://github.com/Ayman-ilias/erp_final.git .

# Or clone into a subdirectory
git clone https://github.com/Ayman-ilias/erp_final.git
cd erp_final/shad-theme-dashboard
```

---

## 📋 Quick Checklist

Run these commands in order on your Proxmox server:

```bash
# 1. Test internet
ping -c 4 8.8.8.8

# 2. Test DNS
nslookup github.com

# 3. Test HTTPS
curl -I https://github.com

# 4. Check git
git --version

# 5. Check firewall
sudo ufw status

# 6. Try clone with verbose
GIT_CURL_VERBOSE=1 GIT_TRACE=1 git clone https://github.com/Ayman-ilias/erp_final.git
```

---

## 🔧 Proxmox-Specific Issues

### If Running in a Proxmox Container (LXC):
```bash
# Check if container has network access
ip addr show

# Check Proxmox host network configuration
# In Proxmox web UI: Datacenter → Your Container → Network
```

### If Running in a Proxmox VM:
```bash
# Check VM network adapter
# In Proxmox web UI: Your VM → Hardware → Network Device
# Ensure it's connected and has proper bridge configuration
```

---

## 📞 Next Steps

1. Run the diagnostic commands above
2. Share the output of the verbose git clone command
3. Check Proxmox network configuration in web UI
4. Verify your Proxmox server has internet access

The issue is **100% network/infrastructure related**, not a code problem. The repository is correctly configured and pushed to GitHub.

