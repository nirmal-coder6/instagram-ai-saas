"""Pydantic schemas for API validation."""
from datetime import datetime
from typing import Optional, List, Any
from pydantic import BaseModel, EmailStr, Field


# ===================
# USER SCHEMAS
# ===================
class UserBase(BaseModel):
    """Base user schema."""
    email: EmailStr
    username: Optional[str] = None
    full_name: Optional[str] = None


class UserCreate(UserBase):
    """User creation schema."""
    password: str = Field(..., min_length=8)


class UserUpdate(BaseModel):
    """User update schema."""
    email: Optional[EmailStr] = None
    username: Optional[str] = None
    full_name: Optional[str] = None
    password: Optional[str] = None


class UserResponse(UserBase):
    """User response schema."""
    id: int
    role: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# ===================
# INSTAGRAM ACCOUNT SCHEMAS
# ===================
class InstagramAccountBase(BaseModel):
    """Base Instagram account schema."""
    instagram_user_id: str
    username: str


class InstagramAccountCreate(InstagramAccountBase):
    """Instagram account creation schema."""
    user_id: int
    access_token: Optional[str] = None
    page_access_token: Optional[str] = None
    page_id: Optional[str] = None


class InstagramAccountUpdate(BaseModel):
    """Instagram account update schema."""
    access_token: Optional[str] = None
    page_access_token: Optional[str] = None
    is_active: Optional[bool] = None


class InstagramAccountResponse(InstagramAccountBase):
    """Instagram account response schema."""
    id: int
    user_id: int
    profile_picture_url: Optional[str]
    bio: Optional[str]
    follower_count: int
    following_count: int
    media_count: int
    is_verified: bool
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# ===================
# CONVERSATION SCHEMAS
# ===================
class ConversationBase(BaseModel):
    """Base conversation schema."""
    instagram_user_id: str
    instagram_username: Optional[str] = None


class ConversationUpdate(BaseModel):
    """Conversation update schema."""
    status: Optional[str] = None
    lead_status: Optional[str] = None
    lead_score: Optional[float] = None
    tags: Optional[List[str]] = None


class ConversationResponse(ConversationBase):
    """Conversation response schema."""
    id: int
    instagram_account_id: int
    instagram_conversation_id: Optional[str]
    status: str
    lead_status: str
    lead_score: float
    tags: List[str]
    last_message_at: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True


# ===================
# MESSAGE SCHEMAS
# ===================
class MessageBase(BaseModel):
    """Base message schema."""
    content: str
    message_type: str = "text"


class MessageCreate(MessageBase):
    """Message creation schema."""
    conversation_id: int


class MessageResponse(MessageBase):
    """Message response schema."""
    id: int
    conversation_id: int
    instagram_message_id: Optional[str]
    from_user: bool
    is_automated: bool
    ai_response: bool
    created_at: datetime

    class Config:
        from_attributes = True


# ===================
# AUTOMATION SCHEMAS
# ===================
class AutomationBase(BaseModel):
    """Base automation schema."""
    name: str
    automation_type: str
    trigger_keywords: List[str] = []
    response_template: Optional[str] = None


class AutomationCreate(AutomationBase):
    """Automation creation schema."""
    instagram_account_id: int
    ai_prompt_id: Optional[int] = None


class AutomationUpdate(BaseModel):
    """Automation update schema."""
    name: Optional[str] = None
    trigger_keywords: Optional[List[str]] = None
    response_template: Optional[str] = None
    ai_prompt_id: Optional[int] = None
    is_active: Optional[bool] = None


class AutomationResponse(AutomationBase):
    """Automation response schema."""
    id: int
    instagram_account_id: int
    ai_prompt_id: Optional[int]
    is_active: bool
    priority: int
    usage_count: int
    last_triggered_at: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True


# ===================
# AI PROMPT SCHEMAS
# ===================
class AIPromptBase(BaseModel):
    """Base AI prompt schema."""
    name: str
    description: Optional[str] = None
    system_prompt: str
    user_prompt_template: Optional[str] = None


class AIPromptCreate(AIPromptBase):
    """AI prompt creation schema."""
    model: Optional[str] = "gpt-3.5-turbo"
    temperature: Optional[float] = 0.7
    max_tokens: Optional[int] = 500


class AIPromptUpdate(BaseModel):
    """AI prompt update schema."""
    name: Optional[str] = None
    description: Optional[str] = None
    system_prompt: Optional[str] = None
    user_prompt_template: Optional[str] = None
    model: Optional[str] = None
    temperature: Optional[float] = None
    max_tokens: Optional[int] = None
    is_active: Optional[bool] = None


class AIPromptResponse(AIPromptBase):
    """AI prompt response schema."""
    id: int
    model: str
    temperature: float
    max_tokens: int
    is_active: bool
    usage_count: int
    created_at: datetime

    class Config:
        from_attributes = True


# ===================
# CAMPAIGN SCHEMAS
# ===================
class CampaignBase(BaseModel):
    """Base campaign schema."""
    name: str
    description: Optional[str] = None
    message_template: Optional[str] = None


class CampaignCreate(CampaignBase):
    """Campaign creation schema."""
    instagram_account_id: int
    target_audience: Optional[dict] = {}


class CampaignUpdate(BaseModel):
    """Campaign update schema."""
    name: Optional[str] = None
    description: Optional[str] = None
    message_template: Optional[str] = None
    is_active: Optional[bool] = None


class CampaignResponse(CampaignBase):
    """Campaign response schema."""
    id: int
    instagram_account_id: int
    target_audience: dict
    scheduled_count: int
    sent_count: int
    delivered_count: int
    opened_count: int
    replied_count: int
    is_active: bool
    started_at: Optional[datetime]
    ended_at: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True


# ===================
# LEAD SCHEMAS
# ===================
class LeadBase(BaseModel):
    """Base lead schema."""
    instagram_user_id: str
    username: Optional[str] = None


class LeadUpdate(BaseModel):
    """Lead update schema."""
    status: Optional[str] = None
    score: Optional[float] = None
    qualifications: Optional[dict] = None
    notes: Optional[str] = None
    assigned_to: Optional[int] = None


class LeadResponse(LeadBase):
    """Lead response schema."""
    id: int
    conversation_id: Optional[int]
    status: str
    score: float
    qualifications: dict
    assigned_to: Optional[int]
    converted_at: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True


# ===================
# WEBHOOK LOG SCHEMAS
# ===================
class WebhookLogResponse(BaseModel):
    """Webhook log response schema."""
    id: int
    webhook_type: Optional[str]
    payload: dict
    signature_valid: Optional[bool]
    processed: bool
    processing_error: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


# ===================
# AI LOG SCHEMAS
# ===================
class AILogResponse(BaseModel):
    """AI log response schema."""
    id: int
    conversation_id: Optional[int]
    message_id: Optional[int]
    prompt_id: Optional[int]
    prompt_text: Optional[str]
    response_text: Optional[str]
    model: Optional[str]
    input_tokens: Optional[int]
    output_tokens: Optional[int]
    latency_ms: Optional[int]
    error: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


# ===================
# CHAT REQUEST/RESPONSE
# ===================
class ChatRequest(BaseModel):
    """Chat request schema."""
    message: str = Field(..., min_length=1)
    conversation_id: Optional[int] = None
    instagram_user_id: Optional[str] = None


class ChatResponse(BaseModel):
    """Chat response schema."""
    response: str
    conversation_id: int
    message_id: int
    is_automated: bool = True


# ===================
# HEALTH CHECK
# ===================
class HealthCheckResponse(BaseModel):
    """Health check response schema."""
    status: str
    database: str
    redis: str
    timestamp: datetime