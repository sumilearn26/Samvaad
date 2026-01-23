import azure.functions as func
import logging
from urllib.parse import parse_qs
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from shared import whatsapp_handler

async def main(req: func.HttpRequest) -> func.HttpResponse:
    logging.info('WhatsApp webhook triggered')
    
    try:
        body = req.get_body().decode('utf-8')
        params = parse_qs(body)
        
        from_number = params.get('From', [''])[0].replace('whatsapp:', '')
        message_body = params.get('Body', [''])[0]
        
        logging.info(f"Received message from {from_number}: {message_body}")
        
        if from_number and message_body:
            response_text = await whatsapp_handler.handle_incoming_message(from_number, message_body)
            logging.info(f"Response: {response_text}")
        
        twiml = '<?xml version="1.0" encoding="UTF-8"?><Response></Response>'
        return func.HttpResponse(
            twiml,
            mimetype="application/xml",
            status_code=200
        )
    except Exception as e:
        logging.error(f"Webhook error: {e}")
        return func.HttpResponse(
            '<?xml version="1.0" encoding="UTF-8"?><Response></Response>',
            mimetype="application/xml",
            status_code=200
        )
