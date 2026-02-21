from datetime import datetime
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from enum import Enum

class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class ScammerTactic(str, Enum):
    PHISHING = "phishing"
    IMPERSONATION = "impersonation"
    URGENCY = "urgency"
    REWARD = "reward"
    TECH_SUPPORT = "tech_support"
    ROMANCE = "romance"

class Message(BaseModel):
    text: str
    sender: str  # 'user' or 'scammer'
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = {}

class ScamDetection(BaseModel):
    is_scam: bool
    confidence: float
    detected_tactics: List[ScammerTactic]
    risk_score: float
    risk_level: RiskLevel
    indicators: List[str]
    ai_explanation: str

class ExtractedIntelligence(BaseModel):
    upi_ids: List[str]
    bank_accounts: List[str]
    urls: List[str]
    phone_numbers: List[str]
    email_addresses: List[str]
    cryptocurrency_wallets: List[str]
    detected_patterns: List[str]
    suspected_organization: Optional[str]
    infrastructure_indicators: List[str]

class ConversationState(BaseModel):
    stage: str
    missing_info: List[str]
    extracted_info: Dict[str, Any]
    scammer_profile: Dict[str, Any]
    engagement_score: float
    deception_active: bool

class HoneypotSession(BaseModel):
    session_id: str
    initial_message: str
    detection_result: ScamDetection
    conversation_log: List[Message]
    extracted_intelligence: ExtractedIntelligence
    conversation_state: ConversationState
    honeypot_persona: str
    duration_seconds: float
    total_turns: int
    termination_reason: Optional[str]
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }