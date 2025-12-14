# Telecom Ticketing Backend - Python FastAPI

A comprehensive telecom ticketing system backend built with FastAPI, mirroring the functionality of the Spring Boot version.

## Features

- **Authentication & Authorization**: JWT-based authentication with role-based access control
- **User Management**: Support for multiple user roles (Customer, Agent, Engineer, Triage Officer, Manager, Admin)
- **Ticket Management**: Full CRUD operations for tickets with status tracking
- **AI Integration**: Google Gemini AI for ticket triage and customer support chat
- **Activity Logging**: Comprehensive activity tracking for all ticket operations
- **Feedback System**: Customer feedback and rating system
- **Geocoding**: Address to coordinates conversion for location-based features

## User Roles

- **ROLE_CUSTOMER**: End users who create tickets
- **ROLE_AGENT**: Support agents who assist customers
- **ROLE_TRIAGE_OFFICER**: Officers who triage and assign tickets
- **ROLE_FIELD_ENGINEER**: Field engineers who work on tickets
- **ROLE_NOC_ENGINEER**: Network Operations Center engineers
- **ROLE_L1_ENGINEER**: Level 1 support engineers
- **ROLE_MANAGER**: Managers with oversight capabilities
- **ROLE_TEAM_LEAD**: Team leaders
- **ROLE_CXO**: Executive level access
- **ROLE_NOC_ADMIN**: NOC administrators
- **ROLE_ADMIN**: System administrators

## Tech Stack

- **FastAPI**: Modern, fast web framework for building APIs
- **SQLAlchemy**: SQL toolkit and ORM
- **MySQL**: Database (compatible with the Spring Boot version)
- **Pydantic**: Data validation using Python type annotations
- **JWT**: JSON Web Tokens for authentication
- **Google Gemini AI**: AI-powered features
- **Geopy**: Geocoding service

## Setup

### 1. Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

Copy `.env.example` to `.env` and fill in your configuration:

```bash
cp .env.example .env
```

Edit `.env` with your settings:
- Database connection string
- JWT secret key
- Gemini API key (optional, for AI features)

### 4. Initialize Database

```bash
python init_db.py
```

This will:
- Create all database tables
- Seed initial roles
- Create a default admin user (username: `admin`, password: `admin123`)

**Important**: Change the default admin password after first login!

### 5. Run the Application

```bash
uvicorn app.main:app --host 0.0.0.0 --port 3000 --reload
```

Or use the provided run script:

```bash
chmod +x run.sh
./run.sh
```

## API Documentation

Once the application is running, visit:

- **Swagger UI**: http://localhost:3000/docs
- **ReDoc**: http://localhost:3000/redoc

## API Endpoints

### Authentication
- `POST /api/v1/auth/login` - User login
- `POST /api/v1/auth/signup` - Customer registration
- `POST /api/v1/auth/signup/internal` - Internal user signup request

### Tickets
- `GET /api/v1/tickets/{id}` - Get ticket details
- `GET /api/v1/tickets/` - Get user's tickets

### Customer
- `POST /api/v1/customer/tickets` - Create ticket
- `GET /api/v1/customer/tickets` - Get customer's tickets
- `POST /api/v1/customer/tickets/{id}/resolve` - Mark ticket as resolved
- `POST /api/v1/customer/tickets/{id}/reopen` - Reopen ticket

### Agent
- `POST /api/v1/agent/tickets` - Create ticket for customer
- `GET /api/v1/agent/tickets` - View all tickets
- `GET /api/v1/agent/feedback` - View all feedback

### Engineer
- `GET /api/v1/engineer/tickets` - Get assigned tickets
- `POST /api/v1/engineer/tickets/update` - Update ticket
- `POST /api/v1/engineer/tickets/{id}/start` - Start work on ticket
- `POST /api/v1/engineer/tickets/{id}/fix` - Mark ticket as fixed

### Triage Officer
- `GET /api/v1/triage/tickets/pending` - Get tickets needing triage
- `POST /api/v1/triage/tickets/{id}/ai-triage` - Get AI triage suggestion
- `POST /api/v1/triage/tickets/{id}/triage` - Manually triage ticket
- `POST /api/v1/triage/tickets/assign` - Assign ticket to engineers

### Admin
- `GET /api/v1/admin/users` - Get all users
- `GET /api/v1/admin/signup-requests` - Get pending signup requests
- `POST /api/v1/admin/signup-requests/approve` - Approve/reject signup
- `POST /api/v1/admin/users/change-role` - Change user roles
- `DELETE /api/v1/admin/users/{id}` - Delete user

### Chat
- `POST /api/v1/chat/` - Chat with AI assistant

## Database Schema

The database schema matches the Spring Boot version with the following main entities:

- **users**: User accounts with roles
- **roles**: User roles
- **teams**: Teams with team leads and members
- **tickets**: Support tickets
- **ticket_activities**: Activity logs for tickets
- **attachments**: File attachments for tickets
- **feedback**: Customer feedback on tickets
- **user_signup_requests**: Pending internal user signup requests

## Development

### Project Structure

```
tele-backend-python/
├── app/
│   ├── api/           # API endpoints/controllers
│   ├── core/          # Core functionality (config, security)
│   ├── db/            # Database configuration
│   ├── models/        # SQLAlchemy models
│   ├── schemas/       # Pydantic schemas (DTOs)
│   ├── services/      # Business logic
│   ├── utils/         # Utility functions
│   └── main.py        # Application entry point
├── venv/              # Virtual environment
├── init_db.py         # Database initialization script
├── requirements.txt   # Python dependencies
├── .env.example       # Environment variables template
└── README.md          # This file
```

### Running Tests

(Tests to be implemented)

```bash
pytest
```

## Migration from Spring Boot

This FastAPI backend provides feature parity with the Spring Boot version:

- ✅ All entities/models
- ✅ All DTOs/schemas
- ✅ JWT authentication
- ✅ Role-based access control
- ✅ All API endpoints
- ✅ AI integration (Gemini)
- ✅ Geocoding service
- ✅ Activity logging
- ✅ Feedback system

## Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| DATABASE_URL | MySQL connection string | Yes |
| JWT_SECRET | Secret key for JWT tokens | Yes |
| JWT_EXPIRATION_MS | Token expiration in milliseconds | No (default: 86400000) |
| GEMINI_API_KEY | Google Gemini API key | No (for AI features) |
| DEBUG | Debug mode | No (default: False) |
| LOG_LEVEL | Logging level | No (default: INFO) |

## License

(Add your license here)

## Contributors

(Add contributors here)
