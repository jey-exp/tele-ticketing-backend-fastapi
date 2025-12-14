from app.models.models import Ticket, AppUser, TicketActivity
from app.schemas.schemas import (
    TicketDetail, TicketSummary, UserResponse, ActivityLogDto
)


def user_to_response(user: AppUser) -> UserResponse:
    """Convert AppUser model to UserResponse schema"""
    return UserResponse(
        id=user.id,
        username=user.username,
        full_name=user.full_name,
        city=user.city,
        state=user.state,
        postal_code=user.postal_code,
        latitude=user.latitude,
        longitude=user.longitude,
        created_at=user.created_at,
        updated_at=user.updated_at
    )


def ticket_to_summary(ticket: Ticket) -> TicketSummary:
    """Convert Ticket model to TicketSummary schema"""
    return TicketSummary(
        id=ticket.id,
        ticket_uid=ticket.ticket_uid,
        title=ticket.title,
        status=ticket.status,
        priority=ticket.priority,
        severity=ticket.severity,
        category=ticket.category,
        created_at=ticket.created_at,
        created_for_name=ticket.created_for.full_name
    )


def ticket_to_detail(ticket: Ticket) -> TicketDetail:
    """Convert Ticket model to TicketDetail schema"""
    return TicketDetail(
        id=ticket.id,
        ticket_uid=ticket.ticket_uid,
        title=ticket.title,
        description=ticket.description,
        status=ticket.status,
        priority=ticket.priority,
        severity=ticket.severity,
        category=ticket.category,
        sla_duration_hours=ticket.sla_duration_hours,
        sla_breach_at=ticket.sla_breach_at,
        created_at=ticket.created_at,
        updated_at=ticket.updated_at,
        resolved_at=ticket.resolved_at,
        created_for=user_to_response(ticket.created_for),
        created_by=user_to_response(ticket.created_by),
        assigned_by=user_to_response(ticket.assigned_by) if ticket.assigned_by else None,
        assigned_to=[user_to_response(u) for u in ticket.assigned_to]
    )


def activity_to_dto(activity: TicketActivity) -> ActivityLogDto:
    """Convert TicketActivity model to ActivityLogDto schema"""
    return ActivityLogDto(
        id=activity.id,
        activity_type=activity.activity_type,
        description=activity.description,
        internal_only=activity.internal_only,
        created_at=activity.created_at,
        user_name=activity.user.full_name
    )
