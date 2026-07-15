from fastapi import APIRouter, Request, HTTPException
from svix.webhooks import Webhook, WebhookVerificationError
import os
import logging
from services.api_gateway.services.db_service import db_service

router = APIRouter()
logger = logging.getLogger(__name__)

# Note: CLERK_WEBHOOK_SECRET must be set in the environment or .env
WEBHOOK_SECRET = os.getenv("CLERK_WEBHOOK_SECRET", "")

@router.post("/clerk")
async def clerk_webhook(request: Request):
    if not WEBHOOK_SECRET:
        # If secret is not set, log warning but don't crash (helpful for testing)
        logger.warning("CLERK_WEBHOOK_SECRET is not set in environment.")
    
    headers = request.headers
    svix_id = headers.get("svix-id")
    svix_timestamp = headers.get("svix-timestamp")
    svix_signature = headers.get("svix-signature")

    if not svix_id or not svix_timestamp or not svix_signature:
        raise HTTPException(status_code=400, detail="Missing svix headers")

    payload = await request.body()
    
    if WEBHOOK_SECRET:
        wh = Webhook(WEBHOOK_SECRET)
        try:
            evt = wh.verify(payload, headers)
        except WebhookVerificationError as e:
            logger.error(f"Webhook verification failed: {e}")
            raise HTTPException(status_code=400, detail="Invalid signature")
    else:
        # Bypass signature verification if secret is empty (for local mock testing only)
        import json
        evt = json.loads(payload)

    event_type = evt.get("type")
    data = evt.get("data", {})

    if event_type == "user.created":
        user_id = data.get("id")
        email_addresses = data.get("email_addresses", [])
        email = email_addresses[0].get("email_address") if email_addresses else None
        
        if user_id and email:
            conn = db_service.get_connection()
            if conn:
                try:
                    with conn.cursor() as cur:
                        cur.execute(
                            "INSERT INTO users (id, email) VALUES (%s, %s) ON CONFLICT (id) DO NOTHING",
                            (user_id, email)
                        )
                    conn.commit()
                    logger.info(f"User {user_id} saved to DB.")
                except Exception as e:
                    conn.rollback()
                    logger.error(f"Database error saving user: {e}")

    return {"success": True}
