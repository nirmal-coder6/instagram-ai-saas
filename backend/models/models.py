"""SQLAlchemy database models."""
from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Text, Boolean, DateTime,
    ForeignKey, Enum, JSON, Float
)
from sqlalchemy.orm import relationship

from backend.database import Base
import enum


class UserRole(enum.Enum):
    """User role enumeration."""
    ADMIN = "admin"
    USER = "user"
    TEST = "test"


class ConversationStatus(enum.Enum):
    """Conversation status enumeration."""
    ACTIVE = "active"
    CLOSED = "closed"
    ARCHIVED = "archived"


class LeadStatus(enum.Enum):
    """Lead status enumeration."""
    NEW = "new"
    QUALIFIED = "qualified"
    CONVERTED = "converted"
    LOST = "lost"


class AutomationType(enum.Enum):
    """Automation type enumeration."""
    KEYWORD_TRIGGER = "keyword_trigger"
    COMMENT_TRIGGER = "comment_trigger"
    AI_CHATBOT = "ai_chatbot"
    SCHEDULED = "scheduled"


class AutomationStatus(enum.Enum):
    """Automation status enumeration."""
    ACTIVE = "active"
    INACTIVE = "inactive"
    PAUSED = "paused"


# ===================
# USER
# ===================
class User(Base):
    """User model."""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    username = Column(String(100), unique=True, index=True)
    hashed_password = Column(String(255))
    full_name = Column(String(255))
    role = Column(Enum(UserRole), default=UserRole.USER)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    instagram_accounts = relationship("InstagramAccount", back_populates="user")


# ===================
# INSTAGRAM ACCOUNT
# ===================
class InstagramAccount(Base):
    """Instagram account model."""
    __tablename__ = "instagram_accounts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    instagram_user_id = Column(String(100), unique=True, index=True)
    username = Column(String(255), nullable=False)
    access_token = Column(Text)
    page_access_token = Column(Text)
    page_id = Column(String(100))
    profile_picture_url = Column(Text)
    bio = Column(Text)
    follower_count = Column(Integer, default=0)
    following_count = Column(Integer, default=0)
    media_count = Column(Integer, default=0)
    is_verified = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="instagram_accounts")
    conversations = relationship("Conversation", back_populates="instagram_account")
    automations = relationship("Automation", back_populates="instagram_account")
    campaigns = relationship("Campaign", back_populates="instagram_account")


# ===================
# CONVERSATION
# ===================
class Conversation(Base):
    """Conversation model."""
    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True, index=True)
    instagram_account_id = Column(Integer, ForeignKey("instagram_accounts.id"), nullable=False)
    instagram_conversation_id = Column(String(100), unique=True, index=True)
    instagram_user_id = Column(String(100), nullable=False)
    instagram_username = Column(String(255))
    status = Column(Enum(ConversationStatus), default=ConversationStatus.ACTIVE)
    lead_status = Column(Enum(LeadStatus), default=LeadStatus.NEW)
    lead_score = Column(Float, default=0.0)
    tags = Column(JSON, default=list)
    extra_data = Column(JSON, default=dict)
    last_message_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    instagram_account = relationship("InstagramAccount", back_populates="conversations")
    messages = relationship("Message", back_populates="conversation", order_by="Message.created_at")


# ===================
# MESSAGE
# ===================
class Message(Base):
    """Message model."""
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id"), nullable=False)
    instagram_message_id = Column(String(100), unique=True, index=True)
    message_type = Column(String(50))  # text, image, video, story, etc.
    content = Column(Text)
    from_user = Column(Boolean, nullable=False)  # True if from IG user, False if from us
    is_automated = Column(Boolean, default=False)
    ai_response = Column(Boolean, default=False)
    extra_data = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    conversation = relationship("Conversation", back_populates="messages")


# ===================
# CAMPAIGN
# ===================
class Campaign(Base):
    """Campaign model."""
    __tablename__ = "campaigns"

    id = Column(Integer, primary_key=True, index=True)
    instagram_account_id = Column(Integer, ForeignKey("instagram_accounts.id"), nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    target_audience = Column(JSON, default=dict)
    message_template = Column(Text)
    scheduled_count = Column(Integer, default=0)
    sent_count = Column(Integer, default=0)
    delivered_count = Column(Integer, default=0)
    opened_count = Column(Integer, default=0)
    replied_count = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    started_at = Column(DateTime)
    ended_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    instagram_account = relationship("InstagramAccount", back_populates="campaigns")


# ===================
# AUTOMATION
# ===================
class Automation(Base):
    """Automation model."""
    __tablename__ = "automations"

    id = Column(Integer, primary_key=True, index=True)
    instagram_account_id = Column(Integer, ForeignKey("instagram_accounts.id"), nullable=False)
    name = Column(String(255), nullable=False)
    automation_type = Column(Enum(AutomationType), nullable=False)
    trigger_keywords = Column(JSON, default=list)  # Keywords that trigger this automation
    response_template = Column(Text)
    ai_prompt_id = Column(Integer, ForeignKey("ai_prompts.id"))
    is_active = Column(Boolean, default=True)
    priority = Column(Integer, default=0)
    usage_count = Column(Integer, default=0)
    last_triggered_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    instagram_account = relationship("InstagramAccount", back_populates="automations")
    ai_prompt = relationship("AIPrompt")


# ===================
# AI PROMPT
# ===================
class AIPrompt(Base):
    """AI Prompt model."""
    __tablename__ = "ai_prompts"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    system_prompt = Column(Text, nullable=False)
    user_prompt_template = Column(Text)
    model = Column(String(100))
    temperature = Column(Float, default=0.7)
    max_tokens = Column(Integer, default=500)
    is_active = Column(Boolean, default=True)
    usage_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ===================
# LEAD
# ===================
class Lead(Base):
    """Lead model."""
    __tablename__ = "leads"

    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id"))
    instagram_user_id = Column(String(100), nullable=False, index=True)
    username = Column(String(255))
    status = Column(Enum(LeadStatus), default=LeadStatus.NEW)
    score = Column(Float, default=0.0)
    qualifications = Column(JSON, default=dict)
    notes = Column(Text)
    assigned_to = Column(Integer, ForeignKey("users.id"))
    converted_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ===================
# WEBHOOK LOG
# ===================
class WebhookLog(Base):
    """Webhook log model."""
    __tablename__ = "webhook_logs"

    id = Column(Integer, primary_key=True, index=True)
    webhook_type = Column(String(50))  # messaging, comments, etc.
    payload = Column(JSON, default=dict)
    headers = Column(JSON, default=dict)
    signature_valid = Column(Boolean)
    processed = Column(Boolean, default=False)
    processing_error = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)


# ===================
# AI LOG
# ===================
class AILog(Base):
    """AI interaction log model."""
    __tablename__ = "ai_logs"

    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id"))
    message_id = Column(Integer, ForeignKey("messages.id"))
    prompt_id = Column(Integer, ForeignKey("ai_prompts.id"))
    prompt_text = Column(Text)
    response_text = Column(Text)
    model = Column(String(100))
    temperature = Column(Float)
    max_tokens = Column(Integer)
    input_tokens = Column(Integer)
    output_tokens = Column(Integer)
    latency_ms = Column(Integer)
    error = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)


# ===================
# CONVERSATION MEMORY
# ===================
class ConversationMemory(Base):
    """AI conversation memory."""
    __tablename__ = "conversation_memories"

    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id"), nullable=False)
    memory_type = Column(String(50))  # summary, facts, context
    content = Column(Text)
    extra_data = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)