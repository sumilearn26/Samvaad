from datetime import datetime, timedelta
from typing import Dict, List, Optional
import uuid
from server.models import (
    Candidate, Interviewer, Message, Interview, 
    InterviewRound, CandidateStatus, TimeSlot, ScheduleOption
)

candidates: Dict[str, Candidate] = {}
interviewers: Dict[str, Interviewer] = {}
messages: Dict[str, List[Message]] = {}

def init_mock_data():
    global interviewers, candidates
    
    base_date = datetime.now().replace(hour=9, minute=0, second=0, microsecond=0)
    
    interviewers = {
        "int_001": Interviewer(
            id="int_001",
            name="Sarah Johnson",
            role="Senior Recruiter",
            rounds=[InterviewRound.RECRUITER_SCREEN],
            calendar=[
                TimeSlot(start=base_date + timedelta(days=1, hours=0), end=base_date + timedelta(days=1, hours=8)),
                TimeSlot(start=base_date + timedelta(days=2, hours=0), end=base_date + timedelta(days=2, hours=8)),
                TimeSlot(start=base_date + timedelta(days=3, hours=2), end=base_date + timedelta(days=3, hours=6)),
            ]
        ),
        "int_002": Interviewer(
            id="int_002",
            name="Michael Chen",
            role="Engineering Manager",
            rounds=[InterviewRound.TECHNICAL],
            calendar=[
                TimeSlot(start=base_date + timedelta(days=1, hours=2), end=base_date + timedelta(days=1, hours=6)),
                TimeSlot(start=base_date + timedelta(days=2, hours=3), end=base_date + timedelta(days=2, hours=7)),
                TimeSlot(start=base_date + timedelta(days=4, hours=0), end=base_date + timedelta(days=4, hours=8)),
            ]
        ),
        "int_003": Interviewer(
            id="int_003",
            name="Emily Rodriguez",
            role="VP of Engineering",
            rounds=[InterviewRound.HIRING_MANAGER],
            calendar=[
                TimeSlot(start=base_date + timedelta(days=2, hours=1), end=base_date + timedelta(days=2, hours=4)),
                TimeSlot(start=base_date + timedelta(days=3, hours=2), end=base_date + timedelta(days=3, hours=5)),
                TimeSlot(start=base_date + timedelta(days=5, hours=0), end=base_date + timedelta(days=5, hours=6)),
            ]
        ),
    }
    
    demo_candidate = Candidate(
        id="cand_001",
        name="Alex Thompson",
        phone="+15551234567",
        email="alex.thompson@email.com",
        role="Software Engineer",
        status=CandidateStatus.APPLIED,
        current_round=None,
        created_at=datetime.now() - timedelta(days=2, hours=11, minutes=49),
        age_display="2 days, 11 hours, 49 minutes"
    )
    candidates["cand_001"] = demo_candidate
    messages["cand_001"] = []

def get_candidate(candidate_id: str) -> Optional[Candidate]:
    return candidates.get(candidate_id)

def get_candidate_by_phone(phone: str) -> Optional[Candidate]:
    for candidate in candidates.values():
        if candidate.phone == phone:
            return candidate
    return None

def update_candidate(candidate: Candidate) -> Candidate:
    candidates[candidate.id] = candidate
    return candidate

def get_all_candidates() -> List[Candidate]:
    return list(candidates.values())

def add_message(candidate_id: str, direction: str, content: str) -> Message:
    msg = Message(
        id=str(uuid.uuid4()),
        candidate_id=candidate_id,
        direction=direction,
        content=content,
        timestamp=datetime.now()
    )
    if candidate_id not in messages:
        messages[candidate_id] = []
    messages[candidate_id].append(msg)
    return msg

def get_messages(candidate_id: str) -> List[Message]:
    return messages.get(candidate_id, [])

def get_interviewers() -> List[Interviewer]:
    return list(interviewers.values())

def get_interviewer(interviewer_id: str) -> Optional[Interviewer]:
    return interviewers.get(interviewer_id)

def get_interviewers_for_round(round: InterviewRound) -> List[Interviewer]:
    return [i for i in interviewers.values() if round in i.rounds]

def create_candidate(name: str, phone: str, email: str, role: str = "Software Engineer") -> Candidate:
    candidate_id = f"cand_{str(uuid.uuid4())[:8]}"
    candidate = Candidate(
        id=candidate_id,
        name=name,
        phone=phone,
        email=email,
        role=role,
        status=CandidateStatus.APPLIED,
        created_at=datetime.now(),
        age_display="Just now"
    )
    candidates[candidate_id] = candidate
    messages[candidate_id] = []
    return candidate

def calculate_age_display(created_at: datetime) -> str:
    delta = datetime.now() - created_at
    days = delta.days
    hours = delta.seconds // 3600
    minutes = (delta.seconds % 3600) // 60
    
    parts = []
    if days > 0:
        parts.append(f"{days} day{'s' if days != 1 else ''}")
    if hours > 0:
        parts.append(f"{hours} hour{'s' if hours != 1 else ''}")
    if minutes > 0 or not parts:
        parts.append(f"{minutes} minute{'s' if minutes != 1 else ''}")
    
    return ", ".join(parts)

init_mock_data()
