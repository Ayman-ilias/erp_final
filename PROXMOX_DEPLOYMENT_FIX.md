# Proxmox Deployment - Network Configuration Fix

## 🔍 Root Causes Identified

### Issue 1: CORS Configuration
**Problem**: Backend CORS was hardcoded with specific IPs (192.168.0.199) that won't work on your Proxmox server.

**Fix**: Made CORS dynamic to accept server IP via environment variable.

### Issue 2: Frontend API URL
**Problem**: Frontend defaults to `http://localhost:8000` which won't work when accessed from browser on different machine.

**Fix**: Use `NEXT_PUBLIC_API_URL` environment variable to set the correct server IP.

### Issue 3: Database Connection
**Status**: ✅ Already correct - uses service name `db` for Docker networking.

---

## 🚀 Deployment Steps

### Step 1: Get Your Proxmox Server IP

```bash
# On your Proxmox server, find the IP address
ip addr show
# or
hostname -I
```

Example output: `192.168.1.100` or `10.0.0.50` (your actual IP)

### Step 2: Create .env File (Optional but Recommended)

```bash
cd ~/erp/shad-theme-dashboard
nano .env
```

Add these lines (replace with your actual server IP):
```bash
# Your Proxmox server IP address
SERVER_IP=192.168.1.100

# Frontend API URL (must be accessible from browser)
NEXT_PUBLIC_API_URL=http://192.168.1.100:8000

# Environment (development or production)
ENVIRONMENT=development
```

### Step 3: Deploy with Environment Variables

**Option A: Using .env file**
```bash
cd ~/erp/shad-theme-dashboard
docker-compose up -d
```

**Option B: Using command line (replace IP with yours)**
```bash
cd ~/erp/shad-theme-dashboard
SERVER_IP=192.168.1.100 \
NEXT_PUBLIC_API_URL=http://192.168.1.100:8000 \
ENVIRONMENT=development \
docker-compose up -d
```

**Option C: Export variables first**
```bash
export SERVER_IP=192.168.1.100
export NEXT_PUBLIC_API_URL=http://192.168.1.100:8000
export ENVIRONMENT=development
docker-compose up -d
```

---

## 🔧 How It Works

### Database Connection (✅ Already Working)
- Backend connects to database using service name: `db`
- This works automatically in Docker network
- No changes needed

### Frontend → Backend Connection
- Frontend runs in browser (client-side)
- Browser needs to reach backend via server IP
- Set `NEXT_PUBLIC_API_URL=http://YOUR_SERVER_IP:8000`

### CORS Configuration
- Backend now accepts requests from your server IP
- Automatically added to CORS origins when `SERVER_IP` is set
- Allows frontend to make API calls

---

## 📋 Verification Checklist

After deployment, verify:

1. **Database Connection**
   ```bash
   docker logs rmg_erp_postgres
   # Should show: "database system is ready to accept connections"
   ```

2. **Backend API**
   ```bash
   curl http://YOUR_SERVER_IP:8000/api/v1/health
   # Should return: {"status":"healthy"}
   ```

3. **Frontend**
   ```bash
   curl http://YOUR_SERVER_IP:2222
   # Should return HTML
   ```

4. **CORS Headers**
   ```bash
   curl -H "Origin: http://YOUR_SERVER_IP:2222" \
        -H "Access-Control-Request-Method: GET" \
        -H "Access-Control-Request-Headers: X-Requested-With" \
        -X OPTIONS \
        http://YOUR_SERVER_IP:8000/api/v1/health
   # Should return CORS headers
   ```

---

## 🐛 Troubleshooting

### Frontend can't connect to backend
**Symptoms**: Network errors in browser console, API calls fail

**Fix**:
1. Check `NEXT_PUBLIC_API_URL` is set correctly
2. Verify backend is accessible: `curl http://YOUR_SERVER_IP:8000/api/v1/health`
3. Check CORS: Backend logs should show allowed origins

### CORS errors in browser
**Symptoms**: "Access to fetch blocked by CORS policy"

**Fix**:
1. Set `SERVER_IP` environment variable
2. Restart backend: `docker-compose restart backend`
3. Check backend logs: `docker logs rmg_erp_backend`

### Database connection errors
**Symptoms**: Backend can't connect to database

**Fix**:
1. Verify database is running: `docker ps | grep postgres`
2. Check database health: `docker logs rmg_erp_postgres`
3. Verify network: All services should be on `erp_network`

---

## 📝 Example Deployment Script

Create `deploy.sh`:

```bash
#!/bin/bash

# Get server IP (first non-loopback IP)
SERVER_IP=$(hostname -I | awk '{print $1}')

echo "Deploying ERP system with server IP: $SERVER_IP"

# Set environment variables
export SERVER_IP=$SERVER_IP
export NEXT_PUBLIC_API_URL=http://$SERVER_IP:8000
export ENVIRONMENT=development

# Deploy
cd ~/erp/shad-theme-dashboard
docker-compose down
docker-compose up -d --build

echo "Deployment complete!"
echo "Frontend: http://$SERVER_IP:2222"
echo "Backend API: http://$SERVER_IP:8000"
echo "API Docs: http://$SERVER_IP:8000/docs"
```

Make it executable:
```bash
chmod +x deploy.sh
./deploy.sh
```

---

## ✅ Summary

**What was fixed:**
1. ✅ CORS now accepts dynamic server IP
2. ✅ Frontend API URL configurable via environment variable
3. ✅ Database connection already working (uses Docker service names)

**What you need to do:**
1. Set `SERVER_IP` environment variable to your Proxmox server IP
2. Set `NEXT_PUBLIC_API_URL` to `http://YOUR_SERVER_IP:8000`
3. Deploy with `docker-compose up -d`

**Result:**
- ✅ Frontend can connect to backend
- ✅ Backend can connect to database
- ✅ All APIs work correctly
- ✅ CORS allows requests from your server IP

