from openai import OpenAI
from datetime import datetime
from typing import Optional
import json
import os

client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

def extract_availability(message: str, reference_date: Optional[datetime] = None) -> dict:
    if reference_date is None:
        reference_date = datetime.now()
    
    prompt = f"""You are an availability extraction assistant. Extract time slots from the user's message.

Current date/time: {reference_date.strftime('%A, %B %d, %Y %I:%M %p')}

User message: "{message}"

Extract availability as JSON with the following structure:
{{
    "slots": [
        {{
            "date": "YYYY-MM-DD",
            "start_time": "HH:MM",
            "end_time": "HH:MM",
            "original_text": "the part of message this refers to"
        }}
    ],
    "timezone": "detected timezone or 'unknown'",
    "clarification_needed": true/false,
    "clarification_question": "question to ask if needed"
}}

Guidelines:
- Convert relative dates (tomorrow, next Monday, etc.) to actual dates
- If only start time is given (e.g., "after 3pm"), assume 4-hour window
- If only date is given, assume full business day (9am-5pm)
- Handle multiple time slots in one message
- Mark clarification_needed if the message is ambiguous

Return only valid JSON."""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            max_tokens=500
        )
        
        content = response.choices[0].message.content or ""
        result = content.strip()
        if result.startswith("```"):
            result = result.split("```")[1]
            if result.startswith("json"):
                result = result[4:]
        return json.loads(result)
    except Exception as e:
        print(f"AI extraction error: {e}")
        return {
            "slots": [],
            "timezone": "unknown",
            "clarification_needed": True,
            "clarification_question": "Could you please share specific dates and times when you're available?"
        }

def generate_candidate_message(context: str, message_type: str, candidate_name: str = "") -> str:
    if not candidate_name and "Candidate " in context:
        parts = context.split("Candidate ")
        if len(parts) > 1:
            candidate_name = parts[1].split(" for ")[0].split(",")[0].strip()
    
    name_instruction = f"Use the candidate's first name '{candidate_name.split()[0]}' directly." if candidate_name else "Use a friendly greeting without placeholder names."
    
    prompts = {
        "shortlisted": f"""Generate a friendly, professional WhatsApp message informing a candidate they've been shortlisted.
Context: {context}
{name_instruction}
IMPORTANT: Do NOT use placeholders like [Candidate's Name]. Write the actual message directly.
Keep it concise (2-3 sentences), warm, and include a brief next step.""",
        
        "availability_request": f"""Generate a friendly WhatsApp message asking a candidate for their availability.
Context: {context}
{name_instruction}
IMPORTANT: Do NOT use placeholders. Write the actual message directly.
Ask for 2-3 time windows, keep it conversational and brief.""",
    }
    
    prompt = prompts.get(message_type, f"Generate a professional WhatsApp message. Context: {context}. {name_instruction}")
    
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=300
        )
        content = response.choices[0].message.content or ""
        result = content.strip()
        
        if candidate_name:
            first_name = candidate_name.split()[0]
            result = result.replace("[Candidate's Name]", first_name)
            result = result.replace("[Name]", first_name)
        result = result.replace("[Your Name]", "The Recruiting Team")
        
        return result
    except Exception as e:
        print(f"Message generation error: {e}")
        return get_fallback_message(message_type, context)

def get_fallback_message(message_type: str, context: str) -> str:
    fallbacks = {
        "shortlisted": "Great news! You've been shortlisted for the next round. We'll be in touch shortly to schedule your interview.",
        "availability_request": "We'd like to schedule your next interview! Could you please share 2-3 time windows when you're available this week?",
    }
    return fallbacks.get(message_type, "Thank you for your patience. We'll be in touch soon.")

def process_candidate_response(message: str, current_state: str) -> dict:
    prompt = f"""Analyze this candidate's WhatsApp response and determine the appropriate action.

Current conversation state: {current_state}
Candidate message: "{message}"

Determine:
1. Intent (confirm_availability, select_option, provide_availability, ask_question, other)
2. If selecting option, which one (A, B, C)
3. If confirming, is it YES or NO
4. Any extracted information

Return JSON:
{{
    "intent": "string",
    "option_selected": "A/B/C or null",
    "confirmation": "yes/no or null",
    "extracted_info": "any relevant details",
    "needs_clarification": true/false,
    "suggested_response": "what to say if clarification needed"
}}"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            max_tokens=300
        )
        content = response.choices[0].message.content or ""
        result = content.strip()
        if result.startswith("```"):
            result = result.split("```")[1]
            if result.startswith("json"):
                result = result[4:]
        return json.loads(result)
    except Exception as e:
        print(f"Response processing error: {e}")
        return {
            "intent": "other",
            "option_selected": None,
            "confirmation": None,
            "extracted_info": message,
            "needs_clarification": True,
            "suggested_response": "I didn't quite understand. Could you please clarify?"
        }
