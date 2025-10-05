# VaanamWeather - Quick Start Guide ⚡

Get your weather API running in **5 minutes**!

---

## 🚀 Fastest Setup (Docker)

### Prerequisites
- Docker installed ([Get Docker](https://docs.docker.com/get-docker/))
- 2GB free RAM

### Steps

```bash
# 1. Clone or download the files
# 2. Navigate to project directory
cd vaanamweather

# 3. Create environment file
cp .env.example .env

# 4. Build and run
docker-compose up -d

# 5. Test it!
curl http://localhost:8000/api/health
```

**Done!** API is running at http://localhost:8000

- 📚 **API Documentation**: http://localhost:8000/docs
- 📊 **Health Check**: http://localhost:8000/api/health

---

## 🐍 Python Setup (No Docker)

### Prerequisites
- Python 3.11+ installed
- pip package manager

### Steps

```bash
# 1. Create virtual environment
python -m venv venv

# 2. Activate environment
# On Mac/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create environment file
cp .env.example .env

# 5. Run the server
python main.py
```

**Running!** Access at http://localhost:8000

---

## ✅ Quick Test

### Test 1: Health Check
```bash
curl http://localhost:8000/api/health
```

Expected: `{"status": "healthy", ...}`

### Test 2: Get Weather Probability
```bash
curl -X POST http://localhost:8000/api/probability \
  -H "Content-Type: application/json" \
  -d '{
    "latitude": 13.0827,
    "longitude": 80.2707,
    "variable": "temperature",
    "threshold": 35,
    "operator": "greater"
  }'
```

Expected: JSON with probability analysis

### Test 3: Get Time Series
```bash
curl -X POST http://localhost:8000/api/timeseries \
  -H "Content-Type: application/json" \
  -d '{
    "latitude": 13.0827,
    "longitude": 80.2707,
    "variable": "precipitation",
    "start_date": "2024-01-01",
    "end_date": "2024-01-31"
  }'
```

Expected: JSON with historical data

---

## 🌐 Using the API

### Browser-Based Testing
Open http://localhost:8000/docs in your browser for interactive API documentation!

### Python Client Example
```python
import requests

# Test connection
response = requests.get("http://localhost:8000/api/health")
print(response.json())

# Calculate probability
payload = {
    "latitude": 13.0827,
    "longitude": 80.2707,
    "variable": "temperature",
    "threshold": 35,
    "operator": "greater"
}
response = requests.post(
    "http://localhost:8000/api/probability",
    json=payload
)
print(response.json())
```

### JavaScript Example
```javascript
// Fetch probability
fetch('http://localhost:8000/api/probability', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    latitude: 13.0827,
    longitude: 80.2707,
    variable: 'temperature',
    threshold: 35,
    operator: 'greater'
  })
})
.then(res => res.json())
.then(data => console.log(data));
```

---

## 🎯 Common Operations

### Using Makefile (Recommended)

```bash
# Install dependencies
make install

# Run development server
make dev

# Build Docker image
make docker-build

# Run Docker container
make docker-run

# View logs
make logs

# Stop container
make docker-stop

# Run tests
make test

# Clean temporary files
make clean
```

### Manual Commands

```bash
# Development server with auto-reload
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Production server
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4

# Run tests
pytest test_api.py -v

# View Docker logs
docker logs -f vaanam-weather-api
```

---

## ☁️ Deploy to Cloud (Production)

### Google Cloud Platform
```bash
# Configure project ID in deploy-gcp.sh
./deploy-gcp.sh
```

### Amazon Web Services
```bash
# Configure AWS credentials
aws configure
./deploy-aws.sh
```

### Microsoft Azure
```bash
# Login to Azure
az login
./deploy-azure.sh
```

---

## 🔧 Configuration

### Environment Variables (.env)

**Minimum Required:**
```bash
HOST=0.0.0.0
PORT=8000
```

**Recommended for Production:**
```bash
HOST=0.0.0.0
PORT=8000
NASA_EARTHDATA_TOKEN=your_token_here
LOG_LEVEL=INFO
ENABLE_CACHE=true
CACHE_TTL_SECONDS=3600
ALLOWED_ORIGINS=https://yourdomain.com
```

**Get NASA Token:**
1. Visit https://urs.earthdata.nasa.gov/
2. Create account
3. Generate token
4. Add to `.env` file

---

## 📊 All Available Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/health` | GET | Service health check |
| `/api/probability` | POST | Calculate weather probability |
| `/api/timeseries` | POST | Get historical time series |
| `/api/opendap` | GET | NASA OPeNDAP data |
| `/api/giovanni` | GET | NASA Giovanni access |
| `/api/rods` | GET | Hydrology data |
| `/api/worldview` | GET | Satellite imagery |
| `/api/earthdata` | GET | Dataset search |
| `/api/inpe` | GET | INPE satellite data |
| `/docs` | GET | Interactive API docs |
| `/redoc` | GET | API documentation |

---

## 🐛 Troubleshooting

### Issue: Port already in use
```bash
# Kill process on port 8000
lsof -ti:8000 | xargs kill -9

# Or change port in .env
PORT=8080
```

### Issue: Docker build fails
```bash
# Clean Docker cache
docker system prune -a

# Rebuild
docker-compose build --no-cache
```

### Issue: Import errors
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Issue: API returns 500 errors
```bash
# Check logs
docker logs vaanam-weather-api

# Or for Python
python main.py  # View console output
```

---

## 📈 Performance Tips

1. **Enable Caching**: Set `ENABLE_CACHE=true` in `.env`
2. **Use Docker**: Better resource management
3. **Scale Workers**: Increase uvicorn workers for production
4. **Cloud Deployment**: Auto-scaling on GCP/AWS/Azure
5. **CDN**: Use CloudFlare or similar for static content

---

## 🔐 Security Checklist

Before deploying to production:

- [ ] Set specific CORS origins (not `*`)
- [ ] Use HTTPS/SSL certificates
- [ ] Store secrets in cloud Secret Manager
- [ ] Enable rate limiting
- [ ] Add API key authentication
- [ ] Regular dependency updates
- [ ] Monitor logs for suspicious activity

---

## 📚 Next Steps

1. **Read Full Documentation**: See `README.md`
2. **Explore API**: Visit http://localhost:8000/docs
3. **Run Tests**: `make test` or `pytest test_api.py`
4. **Integrate Frontend**: Use API endpoints in your app
5. **Deploy to Cloud**: Choose GCP, AWS, or Azure
6. **Monitor**: Set up logging and alerts

---

## 🎯 Example Use Cases

### Weather App
```python
# Get current conditions probability
response = requests.post(url, json={
    "latitude": user_lat,
    "longitude": user_lon,
    "variable": "temperature",
    "threshold": 35,
    "operator": "greater"
})
hot_probability = response.json()["probability_analysis"]["probability"]
```

### Agriculture Dashboard
```python
# Check drought risk
response = requests.post(url, json={
    "latitude": farm_lat,
    "longitude": farm_lon,
    "variable": "precipitation",
    "threshold": 10,
    "operator": "less",
    "start_date": "2024-06-01",
    "end_date": "2024-09-30"
})
```

### Climate Research
```python
# Historical analysis
response = requests.post(f"{url}/api/timeseries", json={
    "latitude": 40.7128,
    "longitude": -74.0060,
    "variable": "temperature",
    "start_date": "2020-01-01",
    "end_date": "2024-12-31"
})
data = response.json()["timeseries"]["data"]
```

---

## 💡 Pro Tips

1. **Batch Requests**: Group multiple location requests
2. **Cache Results**: Store frequently requested data locally
3. **Async Calls**: Use `asyncio` or `httpx` for parallel requests
4. **Error Handling**: Always wrap API calls in try-except
5. **Timeout Settings**: Set reasonable timeouts (30s recommended)

---

## 🤝 Getting Help

- **Documentation**: See `README.md` for detailed info
- **API Docs**: http://localhost:8000/docs
- **Issues**: Report bugs on GitHub
- **Community**: Join our Discord/Slack

---

## ✨ Quick Commands Reference

```bash
# Start
make docker-run          # Docker
python main.py           # Python

# Test
curl localhost:8000/api/health
make test

# Stop
make docker-stop         # Docker
Ctrl+C                   # Python

# Deploy
./deploy-gcp.sh         # Google Cloud
./deploy-aws.sh         # AWS
./deploy-azure.sh       # Azure

# Monitor
make logs               # Docker logs
docker stats            # Container stats
```

---

**You're all set! 🎉 Start building amazing weather applications with VaanamWeather API!**

For detailed documentation, see `README.md`