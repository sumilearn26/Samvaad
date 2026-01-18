import os
from datetime import datetime
from typing import Optional
from server import storage, ai_service, scheduler
from server.models import Candidate, CandidateStatus, TimeSlot

def is_twilio_configured():
    return bool(os.environ.get("TWILIO_ACCOUNT_SID") and os.environ.get("TWILIO_AUTH_TOKEN"))

async def send_whatsapp_message(to: str, message: str) -> dict:
    storage.add_message(
        candidate_id=get_candidate_id_by_phone(to),
        direction="outbound",
        content=message
    )
    
    if is_twilio_configured():
        try:
            from twilio.rest import Client
            client = Client(
                os.environ.get("TWILIO_ACCOUNT_SID"),
                os.environ.get("TWILIO_AUTH_TOKEN")
            )
            
            twilio_number = os.environ.get('TWILIO_PHONE_NUMBER', '')
            from_number = twilio_number if twilio_number.startswith('whatsapp:') else f"whatsapp:{twilio_number}"
            to_number = to if to.startswith('whatsapp:') else f"whatsapp:{to}"
            
            msg = client.messages.create(
                body=message,
                from_=from_number,
                to=to_number
            )
            return {"status": "sent", "sid": msg.sid}
        except Exception as e:
            print(f"Twilio error: {e}")
            return {"status": "simulated", "error": str(e)}
    
    return {"status": "simulated", "message": "Twilio not configured - message logged only"}

def get_candidate_id_by_phone(phone: str) -> str:
    candidate = storage.get_candidate_by_phone(phone)
    return candidate.id if candidate else "unknown"

async def handle_incoming_message(from_number: str, message_body: str) -> str:
    candidate = storage.get_candidate_by_phone(from_number)
    
    if not candidate:
        return "Thank you for reaching out! Please contact our recruiting team to get started."
    
    storage.add_message(candidate.id, "inbound", message_body)
    candidate.last_message_at = datetime.now()
    
    response = await process_message_for_state(candidate, message_body)
    
    await send_whatsapp_message(candidate.phone, response)
    
    return response

async def process_message_for_state(candidate: Candidate, message: str) -> str:
    state = candidate.conversation_state
    
    if state == "awaiting_availability":
        extraction = ai_service.extract_availability(message)
        
        if extraction.get("clarification_needed"):
            return extraction.get("clarification_question", 
                "Could you please share specific dates and times when you're available?")
        
        slots = []
        for slot_data in extraction.get("slots", []):
            try:
                date_str = slot_data["date"]
                start_str = slot_data["start_time"]
                end_str = slot_data["end_time"]
                
                start = datetime.strptime(f"{date_str} {start_str}", "%Y-%m-%d %H:%M")
                end = datetime.strptime(f"{date_str} {end_str}", "%Y-%m-%d %H:%M")
                
                slots.append(TimeSlot(start=start, end=end))
            except Exception as e:
                print(f"Slot parsing error: {e}")
                continue
        
        if not slots:
            return "I couldn't quite understand those times. Could you please share your availability like 'Tomorrow 2-5pm' or 'Monday and Tuesday afternoon'?"
        
        candidate.availability_slots = slots
        candidate.conversation_state = "confirming_availability"
        storage.update_candidate(candidate)
        
        slots_text = "\n".join([
            f"• {s.start.strftime('%A, %B %d: %I:%M %p')} - {s.end.strftime('%I:%M %p')}"
            for s in slots
        ])
        
        return f"I understood your availability as:\n{slots_text}\n\nReply YES to confirm or share updated times."
    
    elif state == "confirming_availability":
        response = ai_service.process_candidate_response(message, state)
        
        if response.get("confirmation") == "yes":
            candidate.conversation_state = "scheduling"
            candidate.status = CandidateStatus.SCHEDULING
            storage.update_candidate(candidate)
            
            options = scheduler.generate_schedule_options(candidate)
            
            if options:
                candidate.schedule_options = options
                candidate.conversation_state = "awaiting_selection"
                candidate.status = CandidateStatus.OPTIONS_SENT
                storage.update_candidate(candidate)
                return scheduler.format_schedule_options_message(options)
            else:
                candidate.conversation_state = "awaiting_availability"
                candidate.status = CandidateStatus.AWAITING_AVAILABILITY
                storage.update_candidate(candidate)
                return "We need a bit more flexibility to fit all your interview rounds. Could you share some additional time windows? Ideally 3-4 hour blocks on weekdays between 9 AM and 5 PM work best."
        else:
            candidate.conversation_state = "awaiting_availability"
            storage.update_candidate(candidate)
            return "No problem! Please share your updated availability."
    
    elif state == "awaiting_selection":
        response = ai_service.process_candidate_response(message, state)
        
        option = response.get("option_selected")
        if option and option in ["A", "B", "C"]:
            result = scheduler.confirm_schedule(candidate, option)
            if result:
                result.conversation_state = "scheduled"
                result.status = CandidateStatus.SCHEDULED
                storage.update_candidate(result)
                
                first_interview = result.interviews[0] if result.interviews else None
                if first_interview and first_interview.scheduled_time:
                    return (
                        f"Excellent! Your interviews are confirmed!\n\n"
                        f"Your first interview ({scheduler.ROUND_DISPLAY_NAMES[first_interview.round]}) "
                        f"is on {first_interview.scheduled_time.strftime('%A, %B %d at %I:%M %p')} "
                        f"with {first_interview.interviewer_name}.\n\n"
                        f"We'll send you a reminder before each interview. Good luck!"
                    )
            return "There was an issue confirming your schedule. Please try again."
        else:
            return "Please reply with A, B, or C to select your preferred interview schedule."
    
    else:
        return ai_service.generate_candidate_message(
            f"Candidate {candidate.name} sent: {message}. Current status: {candidate.status.value}",
            "general_response"
        )

async def trigger_status_update(candidate_id: str, new_status: CandidateStatus, custom_message: Optional[str] = None) -> dict:
    candidate = storage.get_candidate(candidate_id)
    if not candidate:
        return {"error": "Candidate not found"}
    
    candidate.status = new_status
    
    if new_status == CandidateStatus.SHORTLISTED:
        message = custom_message or ai_service.generate_candidate_message(
            f"Candidate {candidate.name} for {candidate.role} position",
            "shortlisted"
        )
        candidate.conversation_state = "idle"
        
    elif new_status == CandidateStatus.AWAITING_AVAILABILITY:
        message = custom_message or ai_service.generate_candidate_message(
            f"Candidate {candidate.name}, scheduling for first interview round",
            "availability_request"
        )
        candidate.conversation_state = "awaiting_availability"
        candidate.current_round = scheduler.ROUND_ORDER[0]
        
    elif new_status == CandidateStatus.IN_PROGRESS:
        message = custom_message or ai_service.generate_candidate_message(
            f"Candidate {candidate.name} moving to next round",
            "next_round"
        )
        
    else:
        message = custom_message or f"Your application status has been updated to: {new_status.value}"
    
    storage.update_candidate(candidate)
    
    result = await send_whatsapp_message(candidate.phone, message)
    
    return {
        "status": "success",
        "message_sent": message,
        "delivery_status": result
    }
