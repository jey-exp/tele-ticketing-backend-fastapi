from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.db.session import get_db
from app.core.security import get_current_user, require_roles
from app.models.models import AppUser, ERole
from app.schemas.schemas import (
    CreateTicketRequest, TicketDetail, TicketSummary, MessageResponse
)
from app.services.ticket_service import TicketService
from app.utils.converters import ticket_to_detail, ticket_to_summary

router = APIRouter(prefix="/api/v1/customer", tags=["Customer"])


@router.post("/tickets", response_model=TicketDetail, status_code=status.HTTP_201_CREATED)
def create_ticket(
    ticket_request: CreateTicketRequest,
    current_user: AppUser = Depends(require_roles([ERole.ROLE_CUSTOMER.value])),
    db: Session = Depends(get_db)
):
    """
    Create a new ticket (customer only)
    """
    ticket_service = TicketService(db)
    ticket = ticket_service.create_ticket_for_customer(ticket_request, current_user)
    return ticket_to_detail(ticket)


@router.get("/tickets", response_model=List[TicketSummary])
def get_my_tickets(
    current_user: AppUser = Depends(require_roles([ERole.ROLE_CUSTOMER.value])),
    db: Session = Depends(get_db)
):
    """
    Get all tickets for the current customer
    """
    ticket_service = TicketService(db)
    tickets = ticket_service.get_tickets_for_customer(current_user.id)
    return [ticket_to_summary(t) for t in tickets]


@router.post("/tickets/{ticket_id}/resolve", response_model=MessageResponse)
def resolve_ticket(
    ticket_id: int,
    current_user: AppUser = Depends(require_roles([ERole.ROLE_CUSTOMER.value])),
    db: Session = Depends(get_db)
):
    """
    Mark a ticket as resolved (customer confirmation)
    """
    from app.models.models import TicketStatus
    
    ticket_service = TicketService(db)
    ticket = ticket_service.get_ticket_by_id(ticket_id)
    
    # Verify the ticket belongs to this customer
    if ticket.created_for_user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only resolve your own tickets"
        )
    
    ticket_service.update_ticket_status(
        ticket_id,
        TicketStatus.RESOLVED,
        current_user,
        comment="Customer confirmed resolution"
    )
    
    return MessageResponse(message="Ticket marked as resolved")


@router.post("/tickets/{ticket_id}/reopen", response_model=MessageResponse)
def reopen_ticket(
    ticket_id: int,
    current_user: AppUser = Depends(require_roles([ERole.ROLE_CUSTOMER.value])),
    db: Session = Depends(get_db)
):
    """
    Reopen a ticket (customer indicates issue persists)
    """
    from app.models.models import TicketStatus
    
    ticket_service = TicketService(db)
    ticket = ticket_service.get_ticket_by_id(ticket_id)
    
    # Verify the ticket belongs to this customer
    if ticket.created_for_user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only reopen your own tickets"
        )
    
    ticket_service.update_ticket_status(
        ticket_id,
        TicketStatus.REOPENED,
        current_user,
        comment="Customer reopened the ticket - issue persists"
    )
    
    return MessageResponse(message="Ticket reopened")
