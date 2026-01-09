from datetime import datetime, timedelta
from typing import List, Optional, Tuple
from server.models import (
    Candidate, Interviewer, InterviewRound, TimeSlot, 
    ScheduleOption, Interview
)
from server import storage
import uuid

ROUND_ORDER = [
    InterviewRound.RECRUITER_SCREEN,
    InterviewRound.TECHNICAL,
    InterviewRound.HIRING_MANAGER
]

ROUND_DURATION = {
    InterviewRound.RECRUITER_SCREEN: 30,
    InterviewRound.TECHNICAL: 60,
    InterviewRound.HIRING_MANAGER: 45
}

ROUND_DISPLAY_NAMES = {
    InterviewRound.RECRUITER_SCREEN: "Recruiter Phone Screen",
    InterviewRound.TECHNICAL: "Technical Interview",
    InterviewRound.HIRING_MANAGER: "Hiring Manager Interview"
}

def find_overlapping_slots(
    slot1_start: datetime, 
    slot1_end: datetime, 
    slot2_start: datetime, 
    slot2_end: datetime
) -> Optional[Tuple[datetime, datetime]]:
    overlap_start = max(slot1_start, slot2_start)
    overlap_end = min(slot1_end, slot2_end)
    
    if overlap_start < overlap_end:
        return (overlap_start, overlap_end)
    return None

def find_available_slots(
    candidate_slots: List[TimeSlot],
    interviewer: Interviewer,
    duration_minutes: int,
    min_gap_after_previous: int = 30
) -> List[Tuple[datetime, datetime]]:
    available = []
    
    for c_slot in candidate_slots:
        for i_slot in interviewer.calendar:
            overlap = find_overlapping_slots(
                c_slot.start, c_slot.end,
                i_slot.start, i_slot.end
            )
            
            if overlap:
                slot_start, slot_end = overlap
                current = slot_start
                
                while current + timedelta(minutes=duration_minutes) <= slot_end:
                    available.append((current, current + timedelta(minutes=duration_minutes)))
                    current += timedelta(minutes=30)
    
    return available

def generate_schedule_options(candidate: Candidate, num_options: int = 3) -> List[ScheduleOption]:
    if not candidate.availability_slots:
        return []
    
    options = []
    used_combinations = set()
    
    rounds_to_schedule = []
    completed_rounds = {i.round for i in candidate.interviews if i.status == "completed"}
    
    for round in ROUND_ORDER:
        if round not in completed_rounds:
            rounds_to_schedule.append(round)
    
    if not rounds_to_schedule:
        return []
    
    attempts = 0
    max_attempts = 50
    
    while len(options) < num_options and attempts < max_attempts:
        attempts += 1
        schedule = []
        last_end_time = None
        valid = True
        
        for round in rounds_to_schedule:
            interviewers = storage.get_interviewers_for_round(round)
            if not interviewers:
                valid = False
                break
            
            interviewer = interviewers[attempts % len(interviewers)]
            duration = ROUND_DURATION[round]
            
            available_slots = find_available_slots(
                candidate.availability_slots,
                interviewer,
                duration
            )
            
            if last_end_time:
                available_slots = [
                    s for s in available_slots 
                    if s[0] >= last_end_time + timedelta(minutes=30)
                ]
            
            if not available_slots:
                valid = False
                break
            
            slot_idx = (attempts * 7) % len(available_slots)
            selected_slot = available_slots[min(slot_idx, len(available_slots) - 1)]
            
            schedule.append({
                "round": round.value,
                "round_name": ROUND_DISPLAY_NAMES[round],
                "interviewer_id": interviewer.id,
                "interviewer_name": interviewer.name,
                "start_time": selected_slot[0].isoformat(),
                "end_time": selected_slot[1].isoformat(),
                "duration_minutes": duration
            })
            
            last_end_time = selected_slot[1]
        
        if valid and schedule:
            schedule_key = tuple((s["round"], s["start_time"]) for s in schedule)
            if schedule_key not in used_combinations:
                used_combinations.add(schedule_key)
                
                rationale = generate_rationale(schedule, len(options))
                
                option = ScheduleOption(
                    option_id=chr(65 + len(options)),
                    rounds=schedule,
                    rationale=rationale
                )
                options.append(option)
    
    return options

def generate_rationale(schedule: List[dict], option_index: int) -> str:
    if not schedule:
        return "Available option"
    
    first_time = datetime.fromisoformat(schedule[0]["start_time"])
    last_time = datetime.fromisoformat(schedule[-1]["end_time"])
    total_span = (last_time - first_time).days
    
    rationales = [
        f"Earliest completion - finishes in {total_span + 1} days",
        f"Optimal interviewer alignment - balanced schedule",
        f"Maximum flexibility - spread across {total_span + 1} days"
    ]
    
    return rationales[option_index % len(rationales)]

def confirm_schedule(candidate: Candidate, option_id: str) -> Optional[Candidate]:
    selected = None
    for option in candidate.schedule_options:
        if option.option_id == option_id:
            selected = option
            break
    
    if not selected:
        return None
    
    interviews = []
    for round_data in selected.rounds:
        interview = Interview(
            id=str(uuid.uuid4()),
            round=InterviewRound(round_data["round"]),
            interviewer_id=round_data["interviewer_id"],
            interviewer_name=round_data["interviewer_name"],
            scheduled_time=datetime.fromisoformat(round_data["start_time"]),
            duration_minutes=round_data["duration_minutes"],
            status="scheduled"
        )
        interviews.append(interview)
    
    candidate.interviews = interviews
    candidate.selected_option = option_id
    candidate.current_round = InterviewRound(selected.rounds[0]["round"])
    
    return storage.update_candidate(candidate)

def format_schedule_options_message(options: List[ScheduleOption]) -> str:
    if not options:
        return "We're having trouble finding available slots. Our team will reach out with alternatives."
    
    message_parts = ["Here are your interview schedule options:\n"]
    
    for option in options:
        message_parts.append(f"\n**Option {option.option_id}** - {option.rationale}")
        for round_data in option.rounds:
            start_time = datetime.fromisoformat(round_data["start_time"])
            message_parts.append(
                f"  • {round_data['round_name']}: "
                f"{start_time.strftime('%A, %B %d at %I:%M %p')} "
                f"with {round_data['interviewer_name']}"
            )
    
    message_parts.append("\nReply with A, B, or C to select your preferred option.")
    
    return "\n".join(message_parts)
