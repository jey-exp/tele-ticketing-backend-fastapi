from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, Enum as SQLEnum, ForeignKey, Table, Numeric, DECIMAL
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
import enum

from app.db.base_class import Base


# Enums
class ERole(str, enum.Enum):
    ROLE_CUSTOMER = "ROLE_CUSTOMER"
    ROLE_AGENT = "ROLE_AGENT"
    ROLE_TRIAGE_OFFICER = "ROLE_TRIAGE_OFFICER"
    ROLE_FIELD_ENGINEER = "ROLE_FIELD_ENGINEER"
    ROLE_NOC_ENGINEER = "ROLE_NOC_ENGINEER"
    ROLE_L1_ENGINEER = "ROLE_L1_ENGINEER"
    ROLE_MANAGER = "ROLE_MANAGER"
    ROLE_TEAM_LEAD = "ROLE_TEAM_LEAD"
    ROLE_CXO = "ROLE_CXO"
    ROLE_NOC_ADMIN = "ROLE_NOC_ADMIN"
    ROLE_ADMIN = "ROLE_ADMIN"


class TicketStatus(str, enum.Enum):
    CREATED = "CREATED"
    AI_TRIAGED = "AI_TRIAGED"
    NEEDS_TRIAGING = "NEEDS_TRIAGING"
    ASSIGNED = "ASSIGNED"
    IN_PROGRESS = "IN_PROGRESS"
    FIXED = "FIXED"
    RESOLVED = "RESOLVED"
    REOPENED = "REOPENED"


class TicketPriority(str, enum.Enum):
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class TicketSeverity(str, enum.Enum):
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    TRIVIAL = "TRIVIAL"


class TicketCategory(str, enum.Enum):
    NETWORK_CONNECTIVITY = "NETWORK_CONNECTIVITY"
    PERFORMANCE_ISSUE = "PERFORMANCE_ISSUE"
    HARDWARE_FAILURE = "HARDWARE_FAILURE"
    INFRASTRUCTURE_PROBLEM = "INFRASTRUCTURE_PROBLEM"
    CONFIGURATION_REQUEST = "CONFIGURATION_REQUEST"
    SECURITY_CONCERN = "SECURITY_CONCERN"
    SERVICE_OUTAGE = "SERVICE_OUTAGE"
    OTHER = "OTHER"


class ActivityType(str, enum.Enum):
    CREATION = "CREATION"
    STATUS_CHANGE = "STATUS_CHANGE"
    PRIORITY_CHANGE = "PRIORITY_CHANGE"
    ASSIGNMENT = "ASSIGNMENT"
    COMMENT = "COMMENT"
    RESOLUTION = "RESOLUTION"
    REOPENED = "REOPENED"
    ATTACHMENT_ADDED = "ATTACHMENT_ADDED"


# Association Tables
user_roles = Table(
    'user_roles',
    Base.metadata,
    Column('user_id', Integer, ForeignKey('users.id', ondelete='CASCADE'), primary_key=True),
    Column('role_id', Integer, ForeignKey('roles.id', ondelete='CASCADE'), primary_key=True)
)

ticket_assignments = Table(
    'ticket_assignments',
    Base.metadata,
    Column('ticket_id', Integer, ForeignKey('tickets.id', ondelete='CASCADE'), primary_key=True),
    Column('user_id', Integer, ForeignKey('users.id', ondelete='CASCADE'), primary_key=True)
)


# Models
class Role(Base):
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(SQLEnum(ERole), nullable=False, unique=True)

    # Relationships
    users = relationship("AppUser", secondary=user_roles, back_populates="roles")


class AppUser(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    city = Column(String(100), nullable=True)
    state = Column(String(100), nullable=True)
    postal_code = Column(String(20), nullable=True)
    latitude = Column(DECIMAL(10, 6), nullable=True)
    longitude = Column(DECIMAL(10, 6), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Foreign Keys
    team_id = Column(Integer, ForeignKey('teams.id', ondelete='SET NULL'), nullable=True)

    # Relationships
    roles = relationship("Role", secondary=user_roles, back_populates="users")
    team = relationship("Team", foreign_keys=[team_id], back_populates="members")
    led_team = relationship("Team", foreign_keys="Team.team_lead_id", back_populates="team_lead", uselist=False)
    
    # Ticket relationships
    created_for_tickets = relationship("Ticket", foreign_keys="Ticket.created_for_user_id", back_populates="created_for")
    created_by_tickets = relationship("Ticket", foreign_keys="Ticket.created_by_user_id", back_populates="created_by")
    assigned_by_tickets = relationship("Ticket", foreign_keys="Ticket.assigned_by_user_id", back_populates="assigned_by")
    assigned_tickets = relationship("Ticket", secondary=ticket_assignments, back_populates="assigned_to")
    
    # Activity and Feedback relationships
    ticket_activities = relationship("TicketActivity", back_populates="user")
    feedbacks = relationship("Feedback", back_populates="user")


class Team(Base):
    __tablename__ = "teams"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(255), unique=True, nullable=False)
    team_lead_id = Column(Integer, ForeignKey('users.id', ondelete='SET NULL'), nullable=True)

    # Relationships
    team_lead = relationship("AppUser", foreign_keys=[team_lead_id], back_populates="led_team")
    members = relationship("AppUser", foreign_keys="AppUser.team_id", back_populates="team")


class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    ticket_uid = Column(String(50), unique=True, nullable=False, index=True)
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=True)
    status = Column(SQLEnum(TicketStatus), nullable=False, default=TicketStatus.CREATED)
    priority = Column(SQLEnum(TicketPriority), nullable=True)
    severity = Column(SQLEnum(TicketSeverity), nullable=True)
    category = Column(SQLEnum(TicketCategory), nullable=False)
    sla_duration_hours = Column(Integer, nullable=True)
    sla_breach_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    resolved_at = Column(DateTime(timezone=True), nullable=True)

    # Foreign Keys
    created_for_user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    created_by_user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    assigned_by_user_id = Column(Integer, ForeignKey('users.id', ondelete='SET NULL'), nullable=True)

    # Relationships
    created_for = relationship("AppUser", foreign_keys=[created_for_user_id], back_populates="created_for_tickets")
    created_by = relationship("AppUser", foreign_keys=[created_by_user_id], back_populates="created_by_tickets")
    assigned_by = relationship("AppUser", foreign_keys=[assigned_by_user_id], back_populates="assigned_by_tickets")
    assigned_to = relationship("AppUser", secondary=ticket_assignments, back_populates="assigned_tickets")
    
    activities = relationship("TicketActivity", back_populates="ticket", cascade="all, delete-orphan")
    attachments = relationship("Attachment", back_populates="ticket", cascade="all, delete-orphan")
    feedback = relationship("Feedback", back_populates="ticket", uselist=False, cascade="all, delete-orphan")


class TicketActivity(Base):
    __tablename__ = "ticket_activities"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    activity_type = Column(SQLEnum(ActivityType), nullable=False)
    description = Column(Text, nullable=True)
    internal_only = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Foreign Keys
    ticket_id = Column(Integer, ForeignKey('tickets.id', ondelete='CASCADE'), nullable=False)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)

    # Relationships
    ticket = relationship("Ticket", back_populates="activities")
    user = relationship("AppUser", back_populates="ticket_activities")


class Attachment(Base):
    __tablename__ = "attachments"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    file_path = Column(String(500), nullable=False)
    file_name = Column(String(255), nullable=False)
    uploaded_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Foreign Keys
    ticket_id = Column(Integer, ForeignKey('tickets.id', ondelete='CASCADE'), nullable=False)

    # Relationships
    ticket = relationship("Ticket", back_populates="attachments")


class Feedback(Base):
    __tablename__ = "feedback"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    rating = Column(Integer, nullable=False)
    comment = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Foreign Keys
    ticket_id = Column(Integer, ForeignKey('tickets.id', ondelete='CASCADE'), nullable=False, unique=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)

    # Relationships
    ticket = relationship("Ticket", back_populates="feedback")
    user = relationship("AppUser", back_populates="feedbacks")


class UserSignupRequest(Base):
    __tablename__ = "user_signup_requests"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(100), unique=True, nullable=False)
    full_name = Column(String(255), nullable=False)
    password = Column(String(255), nullable=False)
    preferred_role = Column(String(50), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
