from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Optional, List, Set
from datetime import datetime
from decimal import Decimal

from app.models.models import (
    ERole, TicketStatus, TicketPriority, TicketSeverity, 
    TicketCategory, ActivityType
)


# Base Schemas
class UserBase(BaseModel):
    username: str
    full_name: str


class UserCreate(UserBase):
    password: str


class UserResponse(UserBase):
    id: int
    city: Optional[str] = None
    state: Optional[str] = None
    postal_code: Optional[str] = None
    latitude: Optional[Decimal] = None
    longitude: Optional[Decimal] = None
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


# Auth Schemas
class LoginRequest(BaseModel):
    username: str
    password: str


class SignupRequest(BaseModel):
    username: str
    password: str
    full_name: str
    city: Optional[str] = None
    state: Optional[str] = None
    postal_code: Optional[str] = None


class InternalSignupRequest(BaseModel):
    username: str
    password: str
    full_name: str
    preferred_role: str


class JwtResponse(BaseModel):
    token: str
    type: str = "Bearer"
    id: int
    username: str
    full_name: str
    roles: List[str]


class MessageResponse(BaseModel):
    message: str


# Role Schemas
class RoleResponse(BaseModel):
    id: int
    name: str
    
    model_config = ConfigDict(from_attributes=True)


# Team Schemas
class TeamBase(BaseModel):
    name: str


class TeamCreate(TeamBase):
    team_lead_id: Optional[int] = None


class TeamUpdate(BaseModel):
    name: Optional[str] = None
    team_lead_id: Optional[int] = None


class TeamSummary(BaseModel):
    id: int
    name: str
    team_lead_name: Optional[str] = None
    member_count: int
    
    model_config = ConfigDict(from_attributes=True)


class TeamDetail(BaseModel):
    id: int
    name: str
    team_lead: Optional[UserResponse] = None
    members: List[UserResponse] = []
    
    model_config = ConfigDict(from_attributes=True)


# Ticket Schemas
class TicketBase(BaseModel):
    title: str
    description: Optional[str] = None
    category: TicketCategory


class CreateTicketRequest(TicketBase):
    pass


class AgentCreateTicketRequest(TicketBase):
    created_for_username: str


class TicketUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[TicketStatus] = None
    priority: Optional[TicketPriority] = None
    severity: Optional[TicketSeverity] = None
    category: Optional[TicketCategory] = None


class TicketSummary(BaseModel):
    id: int
    ticket_uid: str
    title: str
    status: TicketStatus
    priority: Optional[TicketPriority] = None
    severity: Optional[TicketSeverity] = None
    category: TicketCategory
    created_at: datetime
    created_for_name: str
    
    model_config = ConfigDict(from_attributes=True)


class TicketDetail(BaseModel):
    id: int
    ticket_uid: str
    title: str
    description: Optional[str] = None
    status: TicketStatus
    priority: Optional[TicketPriority] = None
    severity: Optional[TicketSeverity] = None
    category: TicketCategory
    sla_duration_hours: Optional[int] = None
    sla_breach_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    resolved_at: Optional[datetime] = None
    created_for: UserResponse
    created_by: UserResponse
    assigned_by: Optional[UserResponse] = None
    assigned_to: List[UserResponse] = []
    
    model_config = ConfigDict(from_attributes=True)


class ReassignTicketRequest(BaseModel):
    ticket_id: int
    engineer_ids: List[int]


# Activity Schemas
class ActivityLogDto(BaseModel):
    id: int
    activity_type: ActivityType
    description: Optional[str] = None
    internal_only: bool
    created_at: datetime
    user_name: str
    
    model_config = ConfigDict(from_attributes=True)


# Feedback Schemas
class FeedbackRequest(BaseModel):
    ticket_id: int
    rating: int = Field(..., ge=1, le=5)
    comment: Optional[str] = None


class FeedbackResponse(BaseModel):
    id: int
    ticket_id: int
    rating: int
    comment: Optional[str] = None
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class AgentFeedbackDto(BaseModel):
    ticket_uid: str
    rating: int
    comment: Optional[str] = None
    customer_name: str
    created_at: datetime


# Dashboard Schemas
class DashboardStats(BaseModel):
    total_tickets: int
    open_tickets: int
    resolved_tickets: int
    pending_tickets: int
    avg_resolution_time_hours: Optional[float] = None


class DashboardActivity(BaseModel):
    ticket_uid: str
    title: str
    status: TicketStatus
    activity_type: ActivityType
    activity_time: datetime


class TimeSeriesDataPoint(BaseModel):
    date: str
    count: int


class AverageResolutionTime(BaseModel):
    category: str
    avg_hours: float


class SatisfactionScore(BaseModel):
    period: str
    score: float


# Engineer Update Schema
class EngineerUpdate(BaseModel):
    ticket_id: int
    status: Optional[TicketStatus] = None
    comment: Optional[str] = None
    internal_only: bool = False


# Triage Schemas
class TriageSuggestion(BaseModel):
    priority: TicketPriority
    severity: TicketSeverity
    suggested_team: Optional[str] = None
    reasoning: str


class AiTriageSuggestion(BaseModel):
    ticket_id: int
    suggestion: TriageSuggestion


# Chat Schemas
class ChatRequest(BaseModel):
    message: str
    ticket_id: Optional[int] = None


class ChatResponse(BaseModel):
    response: str
    ticket_id: Optional[int] = None


# Coordinates Schema
class Coordinates(BaseModel):
    latitude: Decimal
    longitude: Decimal


# Notification Schema
class NotificationDto(BaseModel):
    id: int
    message: str
    created_at: datetime
    read: bool = False


# Ticket Filter Schema
class TicketFilter(BaseModel):
    status: Optional[TicketStatus] = None
    priority: Optional[TicketPriority] = None
    severity: Optional[TicketSeverity] = None
    category: Optional[TicketCategory] = None
    assigned_to_me: Optional[bool] = None
    created_by_me: Optional[bool] = None


# Role Change Request
class RoleChangeRequest(BaseModel):
    user_id: int
    new_roles: List[str]


# Approve Signup Request
class ApproveSignupRequest(BaseModel):
    request_id: int
    approved: bool
    assigned_role: Optional[str] = None


# Team Member Update Request
class TeamMemberUpdateRequest(BaseModel):
    user_id: int
    team_id: Optional[int] = None
