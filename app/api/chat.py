from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.security import get_current_user
from app.models.models import AppUser
from app.schemas.schemas import ChatRequest, ChatResponse
from app.services.ai_service import AIService
from app.services.ticket_service import TicketService

router = APIRouter(prefix="/api/v1/chat", tags=["Chat"])


@router.post("/", response_model=ChatResponse)
def chat(
    chat_request: ChatRequest,
    current_user: AppUser = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Chat with AI assistant
    """
    ai_service = AIService()
    ticket_service = TicketService(db)
    
    ticket_context = None
    if chat_request.ticket_id:
        ticket_context = ticket_service.get_ticket_by_id(chat_request.ticket_id)
    
    response = ai_service.chat_assistant(chat_request.message, ticket_context)
    
    return ChatResponse(
        response=response,
        ticket_id=chat_request.ticket_id
    )
