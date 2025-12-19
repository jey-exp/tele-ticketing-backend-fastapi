from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.schemas import (
    LoginRequest, SignupRequest, InternalSignupRequest,
    JwtResponse, MessageResponse
)
from app.services.auth_service import AuthService

router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])


@router.post("/signin", response_model=JwtResponse)
def login(
    login_request: LoginRequest,
    db: Session = Depends(get_db)
):
    """
    Authenticate user and return JWT token
    """
    auth_service = AuthService(db)
    
    user = auth_service.authenticate_user(
        login_request.username,
        login_request.password
    )
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password"
        )
    
    return auth_service.create_jwt_response(user)


@router.post("/signup", response_model=MessageResponse)
def signup(
    signup_request: SignupRequest,
    db: Session = Depends(get_db)
):
    """
    Register a new customer user
    """
    auth_service = AuthService(db)
    
    try:
        user = auth_service.register_customer(signup_request)
        return MessageResponse(
            message=f"User '{user.username}' registered successfully as customer"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Registration failed: {str(e)}"
        )


@router.post("/signup/internal", response_model=MessageResponse)
def signup_internal(
    signup_request: InternalSignupRequest,
    db: Session = Depends(get_db)
):
    """
    Create a signup request for internal users (requires admin approval)
    """
    auth_service = AuthService(db)
    
    try:
        signup_req = auth_service.register_internal_user_request(signup_request)
        return MessageResponse(
            message=f"Signup request created for '{signup_req.username}'. Awaiting admin approval."
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Signup request failed: {str(e)}"
        )
