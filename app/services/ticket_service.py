from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
from fastapi import HTTPException, status
from typing import List, Optional
from datetime import datetime
import time

from app.models.models import (
    Ticket, AppUser, TicketActivity, ActivityType, 
    TicketStatus, TicketPriority, TicketSeverity, TicketCategory
)
from app.schemas.schemas import (
    CreateTicketRequest, AgentCreateTicketRequest, TicketDetail, 
    TicketSummary, TicketUpdate, ReassignTicketRequest
)


class TicketService:
    def __init__(self, db: Session):
        self.db = db

    def create_ticket_for_customer(
        self, 
        ticket_request: CreateTicketRequest, 
        current_user: AppUser
    ) -> Ticket:
        """Create a ticket for the current customer user"""
        # Generate unique ticket UID
        ticket_uid = f"TK-{int(time.time() * 1000)}"
        
        new_ticket = Ticket(
            ticket_uid=ticket_uid,
            title=ticket_request.title,
            description=ticket_request.description,
            category=ticket_request.category,
            status=TicketStatus.CREATED,
            created_for_user_id=current_user.id,
            created_by_user_id=current_user.id
        )
        
        self.db.add(new_ticket)
        self.db.flush()
        
        # Create activity log
        activity = TicketActivity(
            ticket_id=new_ticket.id,
            user_id=current_user.id,
            activity_type=ActivityType.CREATION,
            description=f"Ticket created by {current_user.full_name}",
            internal_only=False
        )
        self.db.add(activity)
        
        self.db.commit()
        self.db.refresh(new_ticket)
        
        return new_ticket

    def create_ticket_by_agent(
        self, 
        ticket_request: AgentCreateTicketRequest, 
        current_user: AppUser
    ) -> Ticket:
        """Create a ticket on behalf of a customer (by agent)"""
        # Find the customer
        customer = self.db.query(AppUser).filter(
            AppUser.username == ticket_request.created_for_username
        ).first()
        
        if not customer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Customer with username '{ticket_request.created_for_username}' not found"
            )
        
        # Generate unique ticket UID
        ticket_uid = f"TK-{int(time.time() * 1000)}"
        
        new_ticket = Ticket(
            ticket_uid=ticket_uid,
            title=ticket_request.title,
            description=ticket_request.description,
            category=ticket_request.category,
            status=TicketStatus.CREATED,
            created_for_user_id=customer.id,
            created_by_user_id=current_user.id
        )
        
        self.db.add(new_ticket)
        self.db.flush()
        
        # Create activity log
        activity = TicketActivity(
            ticket_id=new_ticket.id,
            user_id=current_user.id,
            activity_type=ActivityType.CREATION,
            description=f"Ticket created by agent {current_user.full_name} for customer {customer.full_name}",
            internal_only=False
        )
        self.db.add(activity)
        
        self.db.commit()
        self.db.refresh(new_ticket)
        
        return new_ticket

    def get_ticket_by_id(self, ticket_id: int) -> Ticket:
        """Get ticket by ID"""
        ticket = self.db.query(Ticket).filter(Ticket.id == ticket_id).first()
        if not ticket:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Ticket with ID {ticket_id} not found"
            )
        return ticket

    def get_tickets_for_customer(self, customer_id: int) -> List[Ticket]:
        """Get all tickets for a specific customer"""
        return self.db.query(Ticket).filter(
            Ticket.created_for_user_id == customer_id
        ).order_by(Ticket.created_at.desc()).all()

    def get_assigned_tickets(self, user_id: int) -> List[Ticket]:
        """Get all tickets assigned to a specific user"""
        user = self.db.query(AppUser).filter(AppUser.id == user_id).first()
        if not user:
            return []
        return user.assigned_tickets

    def update_ticket_status(
        self, 
        ticket_id: int, 
        new_status: TicketStatus, 
        current_user: AppUser,
        comment: Optional[str] = None,
        internal_only: bool = False
    ) -> Ticket:
        """Update ticket status"""
        ticket = self.get_ticket_by_id(ticket_id)
        
        old_status = ticket.status
        ticket.status = new_status
        
        # If resolved, set resolved_at
        if new_status == TicketStatus.RESOLVED:
            ticket.resolved_at = datetime.utcnow()
        
        # Create activity log
        description = f"Status changed from {old_status.value} to {new_status.value}"
        if comment:
            description += f": {comment}"
        
        activity = TicketActivity(
            ticket_id=ticket.id,
            user_id=current_user.id,
            activity_type=ActivityType.STATUS_CHANGE,
            description=description,
            internal_only=internal_only
        )
        self.db.add(activity)
        
        self.db.commit()
        self.db.refresh(ticket)
        
        return ticket

    def assign_ticket(
        self, 
        ticket_id: int, 
        engineer_ids: List[int], 
        current_user: AppUser
    ) -> Ticket:
        """Assign ticket to engineers"""
        ticket = self.get_ticket_by_id(ticket_id)
        
        # Clear existing assignments
        ticket.assigned_to.clear()
        
        # Add new assignments
        engineers = self.db.query(AppUser).filter(AppUser.id.in_(engineer_ids)).all()
        
        if len(engineers) != len(engineer_ids):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="One or more engineers not found"
            )
        
        for engineer in engineers:
            ticket.assigned_to.append(engineer)
        
        ticket.assigned_by_user_id = current_user.id
        ticket.status = TicketStatus.ASSIGNED
        
        # Create activity log
        engineer_names = ", ".join([e.full_name for e in engineers])
        activity = TicketActivity(
            ticket_id=ticket.id,
            user_id=current_user.id,
            activity_type=ActivityType.ASSIGNMENT,
            description=f"Ticket assigned to: {engineer_names}",
            internal_only=False
        )
        self.db.add(activity)
        
        self.db.commit()
        self.db.refresh(ticket)
        
        return ticket

    def add_comment(
        self, 
        ticket_id: int, 
        comment: str, 
        current_user: AppUser,
        internal_only: bool = False
    ) -> TicketActivity:
        """Add a comment to a ticket"""
        ticket = self.get_ticket_by_id(ticket_id)
        
        activity = TicketActivity(
            ticket_id=ticket.id,
            user_id=current_user.id,
            activity_type=ActivityType.COMMENT,
            description=comment,
            internal_only=internal_only
        )
        self.db.add(activity)
        self.db.commit()
        self.db.refresh(activity)
        
        return activity

    def get_ticket_activities(
        self, 
        ticket_id: int, 
        include_internal: bool = False
    ) -> List[TicketActivity]:
        """Get all activities for a ticket"""
        query = self.db.query(TicketActivity).filter(
            TicketActivity.ticket_id == ticket_id
        )
        
        if not include_internal:
            query = query.filter(TicketActivity.internal_only == False)
        
        return query.order_by(TicketActivity.created_at.desc()).all()

    def update_ticket_priority(
        self, 
        ticket_id: int, 
        priority: TicketPriority, 
        current_user: AppUser
    ) -> Ticket:
        """Update ticket priority"""
        ticket = self.get_ticket_by_id(ticket_id)
        
        old_priority = ticket.priority
        ticket.priority = priority
        
        # Create activity log
        activity = TicketActivity(
            ticket_id=ticket.id,
            user_id=current_user.id,
            activity_type=ActivityType.PRIORITY_CHANGE,
            description=f"Priority changed from {old_priority} to {priority.value}",
            internal_only=False
        )
        self.db.add(activity)
        
        self.db.commit()
        self.db.refresh(ticket)
        
        return ticket

    def update_ticket_severity(
        self, 
        ticket_id: int, 
        severity: TicketSeverity, 
        current_user: AppUser
    ) -> Ticket:
        """Update ticket severity"""
        ticket = self.get_ticket_by_id(ticket_id)
        
        ticket.severity = severity
        
        self.db.commit()
        self.db.refresh(ticket)
        
        return ticket
