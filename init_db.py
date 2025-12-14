"""
Database initialization script
Creates initial roles and optionally a default admin user
"""
from sqlalchemy.orm import Session
from app.db.session import SessionLocal, engine
from app.db.base_class import Base
from app.models.models import Role, ERole, AppUser
from app.core.security import get_password_hash
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def init_roles(db: Session):
    """Initialize all roles in the database"""
    logger.info("Initializing roles...")
    
    roles_to_create = [
        ERole.ROLE_CUSTOMER,
        ERole.ROLE_AGENT,
        ERole.ROLE_TRIAGE_OFFICER,
        ERole.ROLE_FIELD_ENGINEER,
        ERole.ROLE_NOC_ENGINEER,
        ERole.ROLE_L1_ENGINEER,
        ERole.ROLE_MANAGER,
        ERole.ROLE_TEAM_LEAD,
        ERole.ROLE_CXO,
        ERole.ROLE_NOC_ADMIN,
        ERole.ROLE_ADMIN
    ]
    
    for role_enum in roles_to_create:
        existing_role = db.query(Role).filter(Role.name == role_enum).first()
        if not existing_role:
            role = Role(name=role_enum)
            db.add(role)
            logger.info(f"Created role: {role_enum.value}")
        else:
            logger.info(f"Role already exists: {role_enum.value}")
    
    db.commit()
    logger.info("Roles initialization complete")


def create_default_admin(db: Session, username: str = "admin", password: str = "admin123", full_name: str = "System Administrator"):
    """Create a default admin user if it doesn't exist"""
    logger.info("Checking for default admin user...")
    
    existing_user = db.query(AppUser).filter(AppUser.username == username).first()
    if existing_user:
        logger.info(f"Admin user '{username}' already exists")
        return
    
    admin_role = db.query(Role).filter(Role.name == ERole.ROLE_ADMIN).first()
    if not admin_role:
        logger.error("Admin role not found. Please run init_roles first.")
        return
    
    admin_user = AppUser(
        username=username,
        password=get_password_hash(password),
        full_name=full_name
    )
    admin_user.roles.append(admin_role)
    
    db.add(admin_user)
    db.commit()
    
    logger.info(f"Default admin user created: {username}")
    logger.warning(f"IMPORTANT: Change the default password for user '{username}'!")


def init_db():
    """Initialize the database with tables and initial data"""
    logger.info("Starting database initialization...")
    
    # Create all tables
    logger.info("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created")
    
    # Create session
    db = SessionLocal()
    
    try:
        # Initialize roles
        init_roles(db)
        
        # Create default admin (optional - comment out if not needed)
        create_default_admin(db)
        
        logger.info("Database initialization complete!")
        
    except Exception as e:
        logger.error(f"Error during database initialization: {str(e)}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    init_db()
