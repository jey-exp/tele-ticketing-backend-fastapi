from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.db.session import get_db
from app.core.security import get_current_user
from app.models.models import AppUser, Ticket
from app.schemas.schemas import (
    CreateTicketRequest, AgentCreateTicketRequest,
    TicketDetail, TicketSummary, MessageResponse
)
from app.services.ticket_service import TicketService
from app.utils.converters import ticket_to_detail, ticket_to_summary

router = APIRouter(prefix="/api/v1/tickets", tags=["Tickets"])


@router.get("/{ticket_id}", response_model=TicketDetail)
def get_ticket(
    ticket_id: int,
    current_user: AppUser = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get ticket details by ID
    """
    ticket_service = TicketService(db)
    ticket = ticket_service.get_ticket_by_id(ticket_id)
    return ticket_to_detail(ticket)


@router.get("/", response_model=List[TicketSummary])
def get_my_tickets(
    current_user: AppUser = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get all tickets for the current user
    """
    ticket_service = TicketService(db)
    tickets = ticket_service.get_tickets_for_customer(current_user.id)
    return [ticket_to_summary(t) for t in tickets]
