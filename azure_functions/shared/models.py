from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from enum import Enum

class CandidateStatus(str, Enum):
    APPLIED = "applied"
    SHORTLISTED = "shortlisted"
    AWAITING_AVAILABILITY = "awaiting_availability"
    SCHEDULING = "scheduling"
    OPTIONS_SENT = "options_sent"
    SCHEDULED = "scheduled"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    REJECTED = "rejected"

class InterviewRound(str, Enum):
    RECRUITER_SCREEN = "recruiter_screen"
    TECHNICAL = "technical"
    HIRING_MANAGER = "hiring_manager"

class TimeSlot(BaseModel):
    start: datetime
    end: datetime

class Interview(BaseModel):
    id: str
    round: InterviewRound
    interviewer_id: str
    interviewer_name: str
    scheduled_time: Optional[datetime] = None
    duration_minutes: int = 60
    status: str = "pending"
    feedback: Optional[str] = None
    score: Optional[int] = None

class ScheduleOption(BaseModel):
    option_id: str
    rounds: List[dict]
    rationale: str

class Candidate(BaseModel):
    id: str
    name: str
    email: str
    phone: str
    role: str = "Software Engineer"
    status: CandidateStatus = CandidateStatus.APPLIED
    current_round: Optional[InterviewRound] = None
    interviews: List[Interview] = []
    availability_slots: List[TimeSlot] = []
    schedule_options: List[ScheduleOption] = []
    selected_option: Optional[str] = None
    conversation_state: str = "idle"
    created_at: datetime = datetime.now()
    last_message_at: Optional[datetime] = None
    age_display: str = ""

class Interviewer(BaseModel):
    id: str
    name: str
    email: str
    rounds: List[InterviewRound]
    calendar: List[TimeSlot] = []

class Message(BaseModel):
    id: str
    candidate_id: str
    direction: str
    content: str
    timestamp: datetime
    status: str = "delivered"
