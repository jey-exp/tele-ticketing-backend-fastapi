from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.db.session import get_db
from app.core.security import require_roles
from app.models.models import AppUser, ERole, TicketStatus, TicketPriority, TicketSeverity
from app.schemas.schemas import (
    TicketSummary, ReassignTicketRequest, MessageResponse,
    AiTriageSuggestion, TriageSuggestion
)
from app.services.ticket_service import TicketService
from app.services.ai_service import AIService
from app.utils.converters import ticket_to_summary

router = APIRouter(prefix="/api/v1/triage", tags=["Triage Officer"])


@router.get("/tickets/pending", response_model=List[TicketSummary])
def get_pending_triage_tickets(
    current_user: AppUser = Depends(require_roles([ERole.ROLE_TRIAGE_OFFICER.value])),
    db: Session = Depends(get_db)
):
    """
    Get all tickets that need triaging
    """
    from app.models.models import Ticket
    
    tickets = db.query(Ticket).filter(
        Ticket.status.in_([TicketStatus.CREATED, TicketStatus.AI_TRIAGED, TicketStatus.NEEDS_TRIAGING])
    ).order_by(Ticket.created_at.desc()).all()
    
    return [ticket_to_summary(t) for t in tickets]


@router.post("/tickets/{ticket_id}/ai-triage", response_model=AiTriageSuggestion)
def get_ai_triage_suggestion(
    ticket_id: int,
    current_user: AppUser = Depends(require_roles([ERole.ROLE_TRIAGE_OFFICER.value])),
    db: Session = Depends(get_db)
):
    """
    Get AI-powered triage suggestion for a ticket
    """
    ticket_service = TicketService(db)
    ai_service = AIService()
    
    ticket = ticket_service.get_ticket_by_id(ticket_id)
    suggestion = ai_service.triage_ticket(ticket)
    
    # Update ticket status to AI_TRIAGED
    ticket.status = TicketStatus.AI_TRIAGED
    db.commit()
    
    return AiTriageSuggestion(
        ticket_id=ticket_id,
        suggestion=suggestion
    )


@router.post("/tickets/{ticket_id}/triage", response_model=MessageResponse)
def triage_ticket(
    ticket_id: int,
    priority: TicketPriority,
    severity: TicketSeverity,
    current_user: AppUser = Depends(require_roles([ERole.ROLE_TRIAGE_OFFICER.value])),
    db: Session = Depends(get_db)
):
    """
    Manually triage a ticket (set priority and severity)
    """
    ticket_service = TicketService(db)
    
    ticket = ticket_service.get_ticket_by_id(ticket_id)
    ticket.priority = priority
    ticket.severity = severity
    ticket.status = TicketStatus.NEEDS_TRIAGING
    
    # Add activity log
    ticket_service.add_comment(
        ticket_id,
        f"Ticket triaged: Priority={priority.value}, Severity={severity.value}",
        current_user,
        internal_only=False
    )
    
    db.commit()
    
    return MessageResponse(message="Ticket triaged successfully")


@router.post("/tickets/assign", response_model=MessageResponse)
def assign_ticket(
    assignment: ReassignTicketRequest,
    current_user: AppUser = Depends(require_roles([ERole.ROLE_TRIAGE_OFFICER.value])),
    db: Session = Depends(get_db)
):
    """
    Assign ticket to engineers
    """
    ticket_service = TicketService(db)
    ticket_service.assign_ticket(
        assignment.ticket_id,
        assignment.engineer_ids,
        current_user
    )
    
    return MessageResponse(message="Ticket assigned successfully")
