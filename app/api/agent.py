from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.db.session import get_db
from app.core.security import require_roles
from app.models.models import AppUser, ERole, TicketStatus
from app.schemas.schemas import (
    AgentCreateTicketRequest, TicketDetail, TicketSummary,
    MessageResponse, AgentFeedbackDto
)
from app.services.ticket_service import TicketService
from app.utils.converters import ticket_to_detail, ticket_to_summary

router = APIRouter(prefix="/api/v1/agent", tags=["Agent"])


@router.post("/tickets", response_model=TicketDetail, status_code=status.HTTP_201_CREATED)
def create_ticket_for_customer(
    ticket_request: AgentCreateTicketRequest,
    current_user: AppUser = Depends(require_roles([ERole.ROLE_AGENT.value])),
    db: Session = Depends(get_db)
):
    """
    Create a ticket on behalf of a customer (agent only)
    """
    ticket_service = TicketService(db)
    ticket = ticket_service.create_ticket_by_agent(ticket_request, current_user)
    return ticket_to_detail(ticket)


@router.get("/tickets", response_model=List[TicketSummary])
def get_all_tickets(
    current_user: AppUser = Depends(require_roles([ERole.ROLE_AGENT.value])),
    db: Session = Depends(get_db)
):
    """
    Get all tickets (agent view)
    """
    from app.models.models import Ticket
    
    tickets = db.query(Ticket).order_by(Ticket.created_at.desc()).all()
    return [ticket_to_summary(t) for t in tickets]


@router.get("/feedback", response_model=List[AgentFeedbackDto])
def get_all_feedback(
    current_user: AppUser = Depends(require_roles([ERole.ROLE_AGENT.value])),
    db: Session = Depends(get_db)
):
    """
    Get all customer feedback (agent view)
    """
    from app.models.models import Feedback
    
    feedbacks = db.query(Feedback).order_by(Feedback.created_at.desc()).all()
    
    return [
        AgentFeedbackDto(
            ticket_uid=f.ticket.ticket_uid,
            rating=f.rating,
            comment=f.comment,
            customer_name=f.user.full_name,
            created_at=f.created_at
        )
        for f in feedbacks
    ]
