"""
Check if customer user exists and create if needed
"""
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.models import AppUser, Role, ERole
from app.core.security import get_password_hash
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_test_users():
    """Create test users for different roles"""
    db = SessionLocal()
    
    try:
        # Check/Create customer user
        customer_user = db.query(AppUser).filter(AppUser.username == "customer").first()
        if not customer_user:
            customer_role = db.query(Role).filter(Role.name == ERole.ROLE_CUSTOMER).first()
            if customer_role:
                customer_user = AppUser(
                    username="customer",
                    password=get_password_hash("customer123"),
                    full_name="Test Customer"
                )
                customer_user.roles.append(customer_role)
                db.add(customer_user)
                db.commit()
                logger.info("Created customer user")
            else:
                logger.error("Customer role not found")
        else:
            logger.info(f"Customer user already exists with {len(customer_user.roles)} roles")
            for role in customer_user.roles:
                logger.info(f"  - {role.name.value}")
        
        # Check/Create agent user
        agent_user = db.query(AppUser).filter(AppUser.username == "agent").first()
        if not agent_user:
            agent_role = db.query(Role).filter(Role.name == ERole.ROLE_AGENT).first()
            if agent_role:
                agent_user = AppUser(
                    username="agent",
                    password=get_password_hash("agent123"),
                    full_name="Test Agent"
                )
                agent_user.roles.append(agent_role)
                db.add(agent_user)
                db.commit()
                logger.info("Created agent user")
            else:
                logger.error("Agent role not found")
        else:
            logger.info(f"Agent user already exists with {len(agent_user.roles)} roles")
            for role in agent_user.roles:
                logger.info(f"  - {role.name.value}")
                
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_test_users()
