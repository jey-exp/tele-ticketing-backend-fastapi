"""
Reset passwords for test users
"""
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.models import AppUser
from app.core.security import get_password_hash
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def reset_passwords():
    """Reset passwords for test users"""
    db = SessionLocal()
    
    try:
        # Reset customer password
        customer_user = db.query(AppUser).filter(AppUser.username == "customer").first()
        if customer_user:
            customer_user.password = get_password_hash("customer123")
            logger.info("Reset customer password")
        
        # Reset agent password
        agent_user = db.query(AppUser).filter(AppUser.username == "agent").first()
        if agent_user:
            agent_user.password = get_password_hash("agent123")
            logger.info("Reset agent password")
        
        # Reset admin password
        admin_user = db.query(AppUser).filter(AppUser.username == "admin").first()
        if admin_user:
            admin_user.password = get_password_hash("admin123")
            logger.info("Reset admin password")
        
        db.commit()
        logger.info("All passwords reset successfully")
                
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    reset_passwords()
