from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.db.session import get_db
from app.core.security import require_roles
from app.models.models import AppUser, ERole, TicketStatus
from app.schemas.schemas import (
    TicketSummary, EngineerUpdate, MessageResponse, ActivityLogDto
)
from app.services.ticket_service import TicketService
from app.utils.converters import ticket_to_summary, activity_to_dto

router = APIRouter(prefix="/api/v1/engineer", tags=["Engineer"])


@router.get("/tickets", response_model=List[TicketSummary])
def get_assigned_tickets(
    current_user: AppUser = Depends(require_roles([
        ERole.ROLE_FIELD_ENGINEER.value,
        ERole.ROLE_NOC_ENGINEER.value,
        ERole.ROLE_L1_ENGINEER.value
    ])),
    db: Session = Depends(get_db)
):
    """
    Get all tickets assigned to the current engineer
    """
    ticket_service = TicketService(db)
    tickets = ticket_service.get_assigned_tickets(current_user.id)
    return [ticket_to_summary(t) for t in tickets]


@router.post("/tickets/update", response_model=MessageResponse)
def update_ticket(
    update: EngineerUpdate,
    current_user: AppUser = Depends(require_roles([
        ERole.ROLE_FIELD_ENGINEER.value,
        ERole.ROLE_NOC_ENGINEER.value,
        ERole.ROLE_L1_ENGINEER.value
    ])),
    db: Session = Depends(get_db)
):
    """
    Update ticket status and add comments (engineer only)
    """
    ticket_service = TicketService(db)
    
    # Verify the ticket is assigned to this engineer
    ticket = ticket_service.get_ticket_by_id(update.ticket_id)
    if current_user not in ticket.assigned_to:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only update tickets assigned to you"
        )
    
    # Update status if provided
    if update.status:
        ticket_service.update_ticket_status(
            update.ticket_id,
            update.status,
            current_user,
            comment=update.comment,
            internal_only=update.internal_only
        )
    elif update.comment:
        # Just add a comment
        ticket_service.add_comment(
            update.ticket_id,
            update.comment,
            current_user,
            internal_only=update.internal_only
        )
    
    return MessageResponse(message="Ticket updated successfully")


@router.post("/tickets/{ticket_id}/start", response_model=MessageResponse)
def start_work(
    ticket_id: int,
    current_user: AppUser = Depends(require_roles([
        ERole.ROLE_FIELD_ENGINEER.value,
        ERole.ROLE_NOC_ENGINEER.value,
        ERole.ROLE_L1_ENGINEER.value
    ])),
    db: Session = Depends(get_db)
):
    """
    Mark ticket as in progress
    """
    ticket_service = TicketService(db)
    
    ticket = ticket_service.get_ticket_by_id(ticket_id)
    if current_user not in ticket.assigned_to:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only update tickets assigned to you"
        )
    
    ticket_service.update_ticket_status(
        ticket_id,
        TicketStatus.IN_PROGRESS,
        current_user,
        comment="Engineer started working on the ticket"
    )
    
    return MessageResponse(message="Ticket marked as in progress")


@router.post("/tickets/{ticket_id}/fix", response_model=MessageResponse)
def mark_fixed(
    ticket_id: int,
    comment: str = None,
    current_user: AppUser = Depends(require_roles([
        ERole.ROLE_FIELD_ENGINEER.value,
        ERole.ROLE_NOC_ENGINEER.value,
        ERole.ROLE_L1_ENGINEER.value
    ])),
    db: Session = Depends(get_db)
):
    """
    Mark ticket as fixed
    """
    ticket_service = TicketService(db)
    
    ticket = ticket_service.get_ticket_by_id(ticket_id)
    if current_user not in ticket.assigned_to:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only update tickets assigned to you"
        )
    
    ticket_service.update_ticket_status(
        ticket_id,
        TicketStatus.FIXED,
        current_user,
        comment=comment or "Engineer marked the ticket as fixed"
    )
    
    return MessageResponse(message="Ticket marked as fixed")
