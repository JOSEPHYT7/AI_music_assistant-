# AI Music Assistant - Deployment Guide

## 🚀 Quick Start (Development)

### Option 1: Simplified Server (No Dependencies)
```bash
cd Backend
python simple_server.py
```
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/api/health

### Option 2: Full Backend (With Dependencies)
```bash
cd Backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Option 3: Docker Compose
```bash
cd Backend
docker-compose up -d
```

## 🏭 Production Deployment

### Prerequisites
- Docker & Docker Compose
- Domain name (optional)
- SSL certificates (for HTTPS)

### Step 1: Environment Setup
```bash
# Create production environment file
cp env.example .env.prod

# Edit production settings
nano .env.prod
```

### Step 2: Production Environment Variables
```env
# Database
MONGODB_URL=mongodb://admin:your-secure-password@mongodb:27017/ai_music_assistant?authSource=admin
MONGO_PASSWORD=your-secure-password

# Security
SECRET_KEY=your-very-secure-secret-key-here
DEBUG=False

# Redis
REDIS_URL=redis://redis:6379

# Application
HOST=0.0.0.0
PORT=8000
```

### Step 3: Deploy with Docker Compose
```bash
# Start production services
docker-compose -f docker-compose.prod.yml up -d

# Check status
docker-compose -f docker-compose.prod.yml ps

# View logs
docker-compose -f docker-compose.prod.yml logs -f backend
```

### Step 4: Verify Deployment
```bash
# Health check
curl http://localhost/api/health

# API documentation
open http://localhost/docs

# Celery monitoring
open http://localhost/flower/
```

## 🔧 Configuration

### Nginx Configuration
The production setup includes Nginx as a reverse proxy with:
- Rate limiting
- Security headers
- File upload handling
- Load balancing

### Resource Limits
- **Backend**: 2GB RAM, 1GB reserved
- **Celery Worker**: 2GB RAM, 1GB reserved (2 replicas)
- **MongoDB**: 1GB RAM, 512MB reserved
- **Redis**: 512MB RAM, 256MB reserved

### Scaling
```bash
# Scale Celery workers
docker-compose -f docker-compose.prod.yml up -d --scale celery_worker=4

# Scale backend (with load balancer)
docker-compose -f docker-compose.prod.yml up -d --scale backend=3
```

## 📊 Monitoring

### Health Checks
- **API Health**: `GET /api/health`
- **System Status**: `GET /api/status`
- **Celery Monitoring**: http://localhost:5555

### Logs
```bash
# View all logs
docker-compose -f docker-compose.prod.yml logs

# View specific service logs
docker-compose -f docker-compose.prod.yml logs backend
docker-compose -f docker-compose.prod.yml logs celery_worker
```

### Metrics
- **Container Stats**: `docker stats`
- **Resource Usage**: `docker-compose -f docker-compose.prod.yml top`

## 🔒 Security

### Environment Security
- Use strong passwords for MongoDB
- Generate secure SECRET_KEY
- Enable HTTPS in production
- Use environment variables for secrets

### Network Security
- Firewall configuration
- SSL/TLS certificates
- Rate limiting (configured in Nginx)

### Data Security
- Regular backups
- Encrypted volumes
- Access control

## 🗄️ Backup & Recovery

### Database Backup
```bash
# Backup MongoDB
docker exec ai_music_mongodb_prod mongodump --out /backup

# Restore MongoDB
docker exec ai_music_mongodb_prod mongorestore /backup
```

### File Backup
```bash
# Backup uploads
docker cp ai_music_backend_prod:/app/uploads ./backup-uploads

# Restore uploads
docker cp ./backup-uploads ai_music_backend_prod:/app/uploads
```

## 🔄 Updates & Maintenance

### Update Application
```bash
# Pull latest changes
git pull origin main

# Rebuild and restart
docker-compose -f docker-compose.prod.yml up -d --build

# Clean up old images
docker system prune -f
```

### Maintenance Tasks
```bash
# Clean up old files
docker exec ai_music_celery_worker_prod celery -A app.core.celery_app call app.tasks.file_cleanup.cleanup_old_files_task

# Restart services
docker-compose -f docker-compose.prod.yml restart backend celery_worker
```

## 🚨 Troubleshooting

### Common Issues

#### 1. Port Already in Use
```bash
# Find process using port
netstat -ano | findstr :8000

# Kill process
taskkill /PID <process_id> /F
```

#### 2. Database Connection Error
```bash
# Check MongoDB status
docker-compose -f docker-compose.prod.yml logs mongodb

# Restart MongoDB
docker-compose -f docker-compose.prod.yml restart mongodb
```

#### 3. Redis Connection Error
```bash
# Check Redis status
docker-compose -f docker-compose.prod.yml logs redis

# Restart Redis
docker-compose -f docker-compose.prod.yml restart redis
```

#### 4. Celery Worker Issues
```bash
# Check worker logs
docker-compose -f docker-compose.prod.yml logs celery_worker

# Restart workers
docker-compose -f docker-compose.prod.yml restart celery_worker
```

### Performance Issues
```bash
# Check resource usage
docker stats

# Scale services
docker-compose -f docker-compose.prod.yml up -d --scale celery_worker=4
```

## 📈 Production Checklist

- [ ] Environment variables configured
- [ ] SSL certificates installed
- [ ] Database backups scheduled
- [ ] Monitoring setup
- [ ] Log rotation configured
- [ ] Security headers enabled
- [ ] Rate limiting configured
- [ ] Health checks working
- [ ] Load testing completed
- [ ] Documentation updated

## 🆘 Support

For production issues:
1. Check logs: `docker-compose -f docker-compose.prod.yml logs`
2. Verify health: `curl http://localhost/api/health`
3. Check resources: `docker stats`
4. Review monitoring: http://localhost:5555

## 📚 Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [MongoDB Documentation](https://docs.mongodb.com/)
- [Redis Documentation](https://redis.io/documentation)
- [Celery Documentation](https://docs.celeryproject.org/)
