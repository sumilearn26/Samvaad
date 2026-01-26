from fastapi import FastAPI, HTTPException, Request, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
import os

from server import storage, whatsapp, scheduler, ai_service
from server.models import Candidate, CandidateStatus, InterviewRound, TimeSlot

app = FastAPI(title="Smart Interview Scheduler", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class StatusUpdateRequest(BaseModel):
    candidate_id: str
    new_status: CandidateStatus
    custom_message: Optional[str] = None

class SendMessageRequest(BaseModel):
    candidate_id: str
    message: str

class CreateCandidateRequest(BaseModel):
    name: str
    phone: str
    email: str
    role: Optional[str] = "Software Engineer"

class SimulateAvailabilityRequest(BaseModel):
    candidate_id: str
    message: str

@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.get("/api/candidates")
async def get_candidates():
    candidates = storage.get_all_candidates()
    result = []
    for c in candidates:
        c.age_display = storage.calculate_age_display(c.created_at)
        result.append(c.model_dump())
    return result

@app.get("/api/candidates/{candidate_id}")
async def get_candidate(candidate_id: str):
    candidate = storage.get_candidate(candidate_id)
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    candidate.age_display = storage.calculate_age_display(candidate.created_at)
    return candidate.model_dump()

@app.post("/api/candidates")
async def create_candidate(request: CreateCandidateRequest):
    candidate = storage.create_candidate(
        name=request.name,
        phone=request.phone,
        email=request.email,
        role=request.role or "Software Engineer"
    )
    return candidate.model_dump()

@app.get("/api/candidates/{candidate_id}/messages")
async def get_candidate_messages(candidate_id: str):
    messages = storage.get_messages(candidate_id)
    return [m.model_dump() for m in messages]

@app.post("/api/candidates/{candidate_id}/status")
async def update_candidate_status(candidate_id: str, request: StatusUpdateRequest):
    result = await whatsapp.trigger_status_update(
        candidate_id=candidate_id,
        new_status=request.new_status,
        custom_message=request.custom_message
    )
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return result

@app.post("/api/candidates/{candidate_id}/send-message")
async def send_message_to_candidate(candidate_id: str, request: SendMessageRequest):
    candidate = storage.get_candidate(candidate_id)
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    
    result = await whatsapp.send_whatsapp_message(candidate.phone, request.message)
    return {"status": "sent", "result": result}

@app.post("/api/candidates/{candidate_id}/simulate-response")
async def simulate_candidate_response(candidate_id: str, request: SimulateAvailabilityRequest):
    candidate = storage.get_candidate(candidate_id)
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    
    response = await whatsapp.handle_incoming_message(candidate.phone, request.message)
    return {"response": response}

@app.get("/api/candidates/{candidate_id}/schedule-options")
async def get_schedule_options(candidate_id: str):
    candidate = storage.get_candidate(candidate_id)
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    
    if not candidate.schedule_options:
        options = scheduler.generate_schedule_options(candidate)
        candidate.schedule_options = options
        storage.update_candidate(candidate)
    
    return [opt.model_dump() for opt in candidate.schedule_options]

@app.post("/api/candidates/{candidate_id}/confirm-schedule/{option_id}")
async def confirm_candidate_schedule(candidate_id: str, option_id: str):
    candidate = storage.get_candidate(candidate_id)
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    
    result = scheduler.confirm_schedule(candidate, option_id)
    if not result:
        raise HTTPException(status_code=400, detail="Invalid option or scheduling error")
    
    return result.model_dump()

@app.get("/api/interviewers")
async def get_interviewers():
    interviewers = storage.get_interviewers()
    return [i.model_dump() for i in interviewers]

@app.get("/api/scheduled-interviews")
async def get_scheduled_interviews():
    candidates = storage.get_all_candidates()
    interviews = []
    for candidate in candidates:
        for interview in candidate.interviews:
            interviews.append({
                "interview": interview.model_dump(),
                "candidate_id": candidate.id,
                "candidate_name": candidate.name,
                "candidate_phone": candidate.phone
            })
    return interviews

@app.post("/api/webhook/whatsapp")
async def whatsapp_webhook(request: Request):
    from fastapi.responses import Response
    try:
        form_data = await request.form()
        from_number_raw = form_data.get("From", "")
        message_body_raw = form_data.get("Body", "")
        from_number = str(from_number_raw).replace("whatsapp:", "") if from_number_raw else ""
        message_body = str(message_body_raw) if message_body_raw else ""
        
        print(f"Webhook received: From={from_number}, Body={message_body}")
        
        if from_number and message_body:
            response_text = await whatsapp.handle_incoming_message(from_number, message_body)
            twiml = f'<?xml version="1.0" encoding="UTF-8"?><Response></Response>'
            return Response(content=twiml, media_type="application/xml")
        
        return Response(content='<?xml version="1.0" encoding="UTF-8"?><Response></Response>', media_type="application/xml")
    except Exception as e:
        print(f"Webhook error: {e}")
        return Response(content='<?xml version="1.0" encoding="UTF-8"?><Response></Response>', media_type="application/xml")

@app.get("/api/webhook/whatsapp")
async def whatsapp_webhook_verify(request: Request):
    return {"status": "webhook_active"}

# Serve static files in production
# Check multiple possible locations for static files
static_dir = None
possible_paths = [
    os.path.join(os.path.dirname(__file__), "static"),  # server/static (Azure)
    os.path.join(os.path.dirname(__file__), "..", "client", "dist"),  # ../client/dist (local)
]
for path in possible_paths:
    if os.path.exists(path) and os.path.isdir(path):
        static_dir = path
        break

if static_dir:
    from fastapi.responses import FileResponse
    
    assets_dir = os.path.join(static_dir, "assets")
    if os.path.exists(assets_dir):
        app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")
    
    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        file_path = os.path.join(static_dir, full_path)
        if os.path.isfile(file_path):
            return FileResponse(file_path)
        return FileResponse(os.path.join(static_dir, "index.html"))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
