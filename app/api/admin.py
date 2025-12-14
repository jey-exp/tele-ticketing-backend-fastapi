from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.db.session import get_db
from app.core.security import require_roles, get_password_hash
from app.models.models import AppUser, ERole, Role, UserSignupRequest
from app.schemas.schemas import (
    MessageResponse, UserResponse, RoleChangeRequest,
    ApproveSignupRequest
)
from app.utils.converters import user_to_response

router = APIRouter(prefix="/api/v1/admin", tags=["Admin"])


@router.get("/users", response_model=List[UserResponse])
def get_all_users(
    current_user: AppUser = Depends(require_roles([ERole.ROLE_ADMIN.value, ERole.ROLE_NOC_ADMIN.value])),
    db: Session = Depends(get_db)
):
    """
    Get all users (admin only)
    """
    users = db.query(AppUser).all()
    return [user_to_response(u) for u in users]


@router.get("/signup-requests")
def get_signup_requests(
    current_user: AppUser = Depends(require_roles([ERole.ROLE_ADMIN.value, ERole.ROLE_NOC_ADMIN.value])),
    db: Session = Depends(get_db)
):
    """
    Get all pending signup requests
    """
    requests = db.query(UserSignupRequest).order_by(UserSignupRequest.created_at.desc()).all()
    
    return [
        {
            "id": req.id,
            "username": req.username,
            "full_name": req.full_name,
            "preferred_role": req.preferred_role,
            "created_at": req.created_at
        }
        for req in requests
    ]


@router.post("/signup-requests/approve", response_model=MessageResponse)
def approve_signup_request(
    approval: ApproveSignupRequest,
    current_user: AppUser = Depends(require_roles([ERole.ROLE_ADMIN.value, ERole.ROLE_NOC_ADMIN.value])),
    db: Session = Depends(get_db)
):
    """
    Approve or reject a signup request
    """
    signup_request = db.query(UserSignupRequest).filter(
        UserSignupRequest.id == approval.request_id
    ).first()
    
    if not signup_request:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Signup request not found"
        )
    
    if not approval.approved:
        # Reject the request
        db.delete(signup_request)
        db.commit()
        return MessageResponse(message="Signup request rejected")
    
    # Approve the request - create the user
    # Determine the role
    role_name = approval.assigned_role or signup_request.preferred_role
    
    # Map string role to ERole enum
    role_mapping = {
        "agent": ERole.ROLE_AGENT,
        "triage_officer": ERole.ROLE_TRIAGE_OFFICER,
        "field_engineer": ERole.ROLE_FIELD_ENGINEER,
        "noc_engineer": ERole.ROLE_NOC_ENGINEER,
        "l1_engineer": ERole.ROLE_L1_ENGINEER,
        "manager": ERole.ROLE_MANAGER,
        "team_lead": ERole.ROLE_TEAM_LEAD,
        "cxo": ERole.ROLE_CXO,
        "noc_admin": ERole.ROLE_NOC_ADMIN,
        "admin": ERole.ROLE_ADMIN
    }
    
    role_enum = role_mapping.get(role_name.lower())
    if not role_enum:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid role: {role_name}"
        )
    
    # Get the role from database
    role = db.query(Role).filter(Role.name == role_enum).first()
    if not role:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Role {role_enum.value} not found in database"
        )
    
    # Create the user
    new_user = AppUser(
        username=signup_request.username,
        password=signup_request.password,  # Already hashed
        full_name=signup_request.full_name
    )
    new_user.roles.append(role)
    
    db.add(new_user)
    db.delete(signup_request)
    db.commit()
    
    return MessageResponse(
        message=f"User '{new_user.username}' created with role {role_enum.value}"
    )


@router.post("/users/change-role", response_model=MessageResponse)
def change_user_role(
    role_change: RoleChangeRequest,
    current_user: AppUser = Depends(require_roles([ERole.ROLE_ADMIN.value])),
    db: Session = Depends(get_db)
):
    """
    Change a user's roles (admin only)
    """
    user = db.query(AppUser).filter(AppUser.id == role_change.user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Clear existing roles
    user.roles.clear()
    
    # Add new roles
    for role_name in role_change.new_roles:
        try:
            role_enum = ERole[role_name]
        except KeyError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid role: {role_name}"
            )
        
        role = db.query(Role).filter(Role.name == role_enum).first()
        if role:
            user.roles.append(role)
    
    db.commit()
    
    return MessageResponse(message=f"Roles updated for user '{user.username}'")


@router.delete("/users/{user_id}", response_model=MessageResponse)
def delete_user(
    user_id: int,
    current_user: AppUser = Depends(require_roles([ERole.ROLE_ADMIN.value])),
    db: Session = Depends(get_db)
):
    """
    Delete a user (admin only)
    """
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You cannot delete yourself"
        )
    
    user = db.query(AppUser).filter(AppUser.id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    db.delete(user)
    db.commit()
    
    return MessageResponse(message=f"User '{user.username}' deleted successfully")
