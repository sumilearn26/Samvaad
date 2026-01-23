from datetime import datetime, timedelta
from typing import List, Optional, Dict
import uuid
from .models import (
    Candidate, Interviewer, Message, CandidateStatus, 
    InterviewRound, TimeSlot
)

candidates_db: Dict[str, Candidate] = {}
messages_db: Dict[str, List[Message]] = {}
interviewers_db: Dict[str, Interviewer] = {}

def init_mock_data():
    global interviewers_db
    
    base_date = datetime.now()
    weekday_offset = (7 - base_date.weekday()) % 7
    if weekday_offset == 0:
        weekday_offset = 7
    next_monday = base_date + timedelta(days=weekday_offset)
    
    interviewer_slots = []
    for day_offset in range(5):
        day = next_monday + timedelta(days=day_offset)
        interviewer_slots.append(TimeSlot(
            start=day.replace(hour=9, minute=0, second=0, microsecond=0),
            end=day.replace(hour=17, minute=0, second=0, microsecond=0)
        ))
    
    interviewers = [
        Interviewer(
            id="int_001",
            name="Emily Rodriguez",
            email="emily.r@company.com",
            rounds=[InterviewRound.RECRUITER_SCREEN],
            calendar=interviewer_slots
        ),
        Interviewer(
            id="int_002",
            name="Michael Chen",
            email="m.chen@company.com",
            rounds=[InterviewRound.TECHNICAL],
            calendar=interviewer_slots
        ),
        Interviewer(
            id="int_003",
            name="Sarah Johnson",
            email="s.johnson@company.com",
            rounds=[InterviewRound.TECHNICAL, InterviewRound.HIRING_MANAGER],
            calendar=interviewer_slots
        ),
        Interviewer(
            id="int_004",
            name="David Park",
            email="d.park@company.com",
            rounds=[InterviewRound.HIRING_MANAGER],
            calendar=interviewer_slots
        ),
    ]
    
    for interviewer in interviewers:
        interviewers_db[interviewer.id] = interviewer

init_mock_data()

def get_all_candidates() -> List[Candidate]:
    return list(candidates_db.values())

def get_candidate(candidate_id: str) -> Optional[Candidate]:
    return candidates_db.get(candidate_id)

def get_candidate_by_phone(phone: str) -> Optional[Candidate]:
    clean_phone = phone.replace("whatsapp:", "").strip()
    for candidate in candidates_db.values():
        candidate_phone = candidate.phone.replace("whatsapp:", "").strip()
        if candidate_phone == clean_phone:
            return candidate
    return None

def create_candidate(name: str, phone: str, email: str, role: str = "Software Engineer") -> Candidate:
    candidate_id = f"cand_{uuid.uuid4().hex[:8]}"
    candidate = Candidate(
        id=candidate_id,
        name=name,
        phone=phone,
        email=email,
        role=role,
        status=CandidateStatus.APPLIED,
        created_at=datetime.now()
    )
    candidates_db[candidate_id] = candidate
    messages_db[candidate_id] = []
    return candidate

def update_candidate(candidate: Candidate) -> Candidate:
    candidates_db[candidate.id] = candidate
    return candidate

def get_messages(candidate_id: str) -> List[Message]:
    return messages_db.get(candidate_id, [])

def add_message(candidate_id: str, direction: str, content: str) -> Message:
    message = Message(
        id=f"msg_{uuid.uuid4().hex[:8]}",
        candidate_id=candidate_id,
        direction=direction,
        content=content,
        timestamp=datetime.now()
    )
    if candidate_id not in messages_db:
        messages_db[candidate_id] = []
    messages_db[candidate_id].append(message)
    return message

def get_interviewers() -> List[Interviewer]:
    return list(interviewers_db.values())

def get_interviewers_for_round(round: InterviewRound) -> List[Interviewer]:
    return [i for i in interviewers_db.values() if round in i.rounds]

def calculate_age_display(created_at: datetime) -> str:
    delta = datetime.now() - created_at
    if delta.days > 0:
        return f"{delta.days}d ago"
    hours = delta.seconds // 3600
    if hours > 0:
        return f"{hours}h ago"
    minutes = delta.seconds // 60
    return f"{minutes}m ago"
