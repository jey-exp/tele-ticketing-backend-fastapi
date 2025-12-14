from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import Optional

from app.models.models import AppUser, Role, ERole, UserSignupRequest
from app.schemas.schemas import SignupRequest, InternalSignupRequest, JwtResponse
from app.core.security import get_password_hash, verify_password, create_access_token
from app.services.geocoding_service import GeocodingService


class AuthService:
    def __init__(self, db: Session):
        self.db = db
        self.geocoding_service = GeocodingService()

    def authenticate_user(self, username: str, password: str) -> Optional[AppUser]:
        """Authenticate user with username and password"""
        user = self.db.query(AppUser).filter(AppUser.username == username).first()
        if not user:
            return None
        if not verify_password(password, user.password):
            return None
        return user

    def create_jwt_response(self, user: AppUser) -> JwtResponse:
        """Create JWT response for authenticated user"""
        access_token = create_access_token(data={"sub": user.username})
        
        role_names = [role.name.value for role in user.roles]
        
        return JwtResponse(
            token=access_token,
            id=user.id,
            username=user.username,
            full_name=user.full_name,
            roles=role_names
        )

    def register_customer(self, signup_request: SignupRequest) -> AppUser:
        """Register a new customer user"""
        # Check if username already exists
        existing_user = self.db.query(AppUser).filter(
            AppUser.username == signup_request.username
        ).first()
        
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already exists"
            )

        # Get customer role
        customer_role = self.db.query(Role).filter(
            Role.name == ERole.ROLE_CUSTOMER
        ).first()
        
        if not customer_role:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Customer role not found in database"
            )

        # Geocode address if provided
        latitude, longitude = None, None
        if signup_request.city and signup_request.state:
            coords = self.geocoding_service.geocode_address(
                signup_request.city,
                signup_request.state,
                signup_request.postal_code
            )
            if coords:
                latitude, longitude = coords

        # Create new user
        new_user = AppUser(
            username=signup_request.username,
            password=get_password_hash(signup_request.password),
            full_name=signup_request.full_name,
            city=signup_request.city,
            state=signup_request.state,
            postal_code=signup_request.postal_code,
            latitude=latitude,
            longitude=longitude
        )
        
        new_user.roles.append(customer_role)
        
        self.db.add(new_user)
        self.db.commit()
        self.db.refresh(new_user)
        
        return new_user

    def register_internal_user_request(self, signup_request: InternalSignupRequest) -> UserSignupRequest:
        """Create a signup request for internal users (requires admin approval)"""
        # Check if username already exists
        existing_user = self.db.query(AppUser).filter(
            AppUser.username == signup_request.username
        ).first()
        
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already exists"
            )

        # Check if request already exists
        existing_request = self.db.query(UserSignupRequest).filter(
            UserSignupRequest.username == signup_request.username
        ).first()
        
        if existing_request:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Signup request already pending"
            )

        # Create signup request
        signup_req = UserSignupRequest(
            username=signup_request.username,
            full_name=signup_request.full_name,
            password=get_password_hash(signup_request.password),
            preferred_role=signup_request.preferred_role
        )
        
        self.db.add(signup_req)
        self.db.commit()
        self.db.refresh(signup_req)
        
        return signup_req
