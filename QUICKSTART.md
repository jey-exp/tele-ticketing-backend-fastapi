# Quick Start Guide

## Prerequisites
✅ Python 3.9+ installed
✅ MySQL database running
✅ Virtual environment created

## Step-by-Step Setup

### 1. Navigate to the project directory
```bash
cd /media/jeygr/Media/Projects/spring-boot/tele-backend-python
```

### 2. Activate virtual environment
```bash
source venv/bin/activate
```

### 3. Verify dependencies are installed
Dependencies are already installed! If you need to reinstall:
```bash
pip install -r requirements.txt
```

### 4. Configure environment variables
Create a `.env` file from the example:
```bash
cp .env.example .env
```

Edit `.env` with your settings:
```env
# Database Configuration
DATABASE_URL=mysql+pymysql://username:password@localhost:3306/tele_ticketing

# JWT Configuration
JWT_SECRET=your_super_secret_jwt_key_change_this
JWT_EXPIRATION_MS=86400000

# AI Configuration (Optional)
GEMINI_API_KEY=your_gemini_api_key_here

# Application Configuration
DEBUG=False
LOG_LEVEL=INFO
```

### 5. Initialize the database
This will create all tables and seed initial data:
```bash
python init_db.py
```

Expected output:
```
INFO:__main__:Starting database initialization...
INFO:__main__:Creating database tables...
INFO:__main__:Database tables created
INFO:__main__:Initializing roles...
INFO:__main__:Created role: ROLE_CUSTOMER
INFO:__main__:Created role: ROLE_AGENT
...
INFO:__main__:Default admin user created: admin
WARNING:__main__:IMPORTANT: Change the default password for user 'admin'!
INFO:__main__:Database initialization complete!
```

### 6. Run the application
```bash
./run.sh
```

Or manually:
```bash
uvicorn app.main:app --host 0.0.0.0 --port 3000 --reload
```

Expected output:
```
INFO:     Will watch for changes in these directories: ['/media/jeygr/Media/Projects/spring-boot/tele-backend-python']
INFO:     Uvicorn running on http://0.0.0.0:3000 (Press CTRL+C to quit)
INFO:     Started reloader process [xxxxx] using WatchFiles
INFO:     Started server process [xxxxx]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

### 7. Access the API
- **API Base URL**: http://localhost:3000
- **Swagger UI**: http://localhost:3000/docs
- **ReDoc**: http://localhost:3000/redoc

## Testing the API

### Test 1: Health Check
```bash
curl http://localhost:3000/health
```

Expected response:
```json
{"status": "healthy"}
```

### Test 2: Login with default admin
```bash
curl -X POST http://localhost:3000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "password": "admin123"
  }'
```

Expected response:
```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "type": "Bearer",
  "id": 1,
  "username": "admin",
  "full_name": "System Administrator",
  "roles": ["ROLE_ADMIN"]
}
```

### Test 3: Register a customer
```bash
curl -X POST http://localhost:3000/api/v1/auth/signup \
  -H "Content-Type: application/json" \
  -d '{
    "username": "customer1",
    "password": "password123",
    "full_name": "John Doe",
    "city": "New York",
    "state": "NY",
    "postal_code": "10001"
  }'
```

### Test 4: Create a ticket (requires authentication)
First, save the token from login, then:
```bash
curl -X POST http://localhost:3000/api/v1/customer/tickets \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -d '{
    "title": "Internet connection issue",
    "description": "My internet has been down for 2 hours",
    "category": "NETWORK_CONNECTIVITY"
  }'
```

## Using Swagger UI (Recommended for Testing)

1. Open http://localhost:3000/docs in your browser
2. Click on "Authorize" button (top right)
3. Login to get a token:
   - Click on `POST /api/v1/auth/login`
   - Click "Try it out"
   - Enter credentials: `{"username": "admin", "password": "admin123"}`
   - Click "Execute"
   - Copy the token from the response
4. Click "Authorize" again and paste the token (without "Bearer" prefix)
5. Now you can test all endpoints!

## Default Credentials

**Admin User:**
- Username: `admin`
- Password: `admin123`
- Roles: `ROLE_ADMIN`

⚠️ **IMPORTANT**: Change this password immediately after first login!

## Common Issues

### Issue: Database connection error
**Solution**: Check your DATABASE_URL in `.env` file. Make sure MySQL is running and credentials are correct.

### Issue: Module not found errors
**Solution**: Make sure virtual environment is activated and dependencies are installed:
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Issue: Port 3000 already in use
**Solution**: Either stop the other service or change the port:
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Issue: JWT token errors
**Solution**: Make sure JWT_SECRET is set in your `.env` file.

## Next Steps

1. **Change default admin password**
2. **Create additional users** via signup endpoints
3. **Test ticket workflow**: Create → Triage → Assign → Work → Resolve
4. **Explore AI features** (requires GEMINI_API_KEY)
5. **Review API documentation** at http://localhost:3000/docs

## Development Tips

### Hot Reload
The `--reload` flag enables automatic reloading when you make code changes.

### Debugging
Set `DEBUG=True` in `.env` for more verbose logging.

### Database Migrations
For schema changes, use Alembic:
```bash
alembic revision --autogenerate -m "description"
alembic upgrade head
```

### Logs
Check `app.log` for application logs.

## Production Deployment

For production, use Gunicorn with Uvicorn workers:
```bash
pip install gunicorn
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:3000
```

## Support

For issues or questions:
1. Check the main README.md
2. Check MIGRATION_SUMMARY.md for feature details
3. Review the Spring Boot version for comparison

Happy coding! 🚀
