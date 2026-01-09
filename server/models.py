from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from enum import Enum

class InterviewRound(str, Enum):
    RECRUITER_SCREEN = "recruiter_screen"
    TECHNICAL = "technical"
    HIRING_MANAGER = "hiring_manager"

class CandidateStatus(str, Enum):
    APPLIED = "applied"
    SHORTLISTED = "shortlisted"
    SCHEDULING = "scheduling"
    AWAITING_AVAILABILITY = "awaiting_availability"
    OPTIONS_SENT = "options_sent"
    SCHEDULED = "scheduled"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    ON_HOLD = "on_hold"
    REJECTED = "rejected"

class TimeSlot(BaseModel):
    start: datetime
    end: datetime
    
class Interviewer(BaseModel):
    id: str
    name: str
    role: str
    rounds: List[InterviewRound]
    calendar: List[TimeSlot] = []

class ScheduleOption(BaseModel):
    option_id: str
    rounds: List[dict]
    rationale: str
    
class Interview(BaseModel):
    id: str
    round: InterviewRound
    interviewer_id: str
    interviewer_name: str
    scheduled_time: Optional[datetime] = None
    duration_minutes: int = 45
    status: str = "pending"

class Candidate(BaseModel):
    id: str
    name: str
    phone: str
    email: str
    role: str = "Software Engineer"
    status: CandidateStatus = CandidateStatus.APPLIED
    current_round: Optional[InterviewRound] = None
    availability_slots: List[TimeSlot] = []
    schedule_options: List[ScheduleOption] = []
    selected_option: Optional[str] = None
    interviews: List[Interview] = []
    conversation_state: str = "idle"
    created_at: datetime = datetime.now()
    last_message_at: Optional[datetime] = None
    age_display: str = ""

class Message(BaseModel):
    id: str
    candidate_id: str
    direction: str
    content: str
    timestamp: datetime = datetime.now()

class StatusUpdate(BaseModel):
    candidate_id: str
    new_status: CandidateStatus
    message: Optional[str] = None
