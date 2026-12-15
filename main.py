import os
import logging
import httpx
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import PlainTextResponse

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("instagram-auto-dm")

app = FastAPI(title="Instagram AI Auto DM Bot")

VERIFY_TOKEN = os.getenv("VERIFY_TOKEN", "autodm_secure_verify_token_123")
ACCESS_TOKEN = os.getenv("ACCESS_TOKEN", "")
TARGET_REEL_ID = os.getenv("TARGET_REEL_ID", "")  # Optional: specific reel ID filter
DM_MESSAGE = os.getenv("DM_MESSAGE", "Hey! Thanks for commenting. Here is your link: https://yourlink.com")


@app.get("/")
async def home():
    return {
        "status": "online",
        "service": "Instagram Auto DM Bot 24/7",
        "target_reel": TARGET_REEL_ID or "All Reels"
    }


@app.get("/webhook")
async def verify_webhook(request: Request):
    mode = request.query_params.get("hub.mode")
    token = request.query_params.get("hub.verify_token")
    challenge = request.query_params.get("hub.challenge")

    if mode == "subscribe" and token == VERIFY_TOKEN and challenge:
        logger.info("Webhook verified successfully!")
        return PlainTextResponse(challenge)

    logger.warning("Webhook verification failed: token mismatch")
    raise HTTPException(status_code=403, detail="Verification failed")


@app.post("/webhook")
async def receive_webhook(request: Request):
    try:
        data = await request.json()
        logger.info(f"Received webhook event: {data}")

        if data.get("object") == "instagram":
            for entry in data.get("entry", []):
                # 1. Handle Comments webhook (Reel / Post comments)
                for change in entry.get("changes", []):
                    if change.get("field") == "comments":
                        value = change.get("value", {})
                        comment_id = value.get("id")
                        text = value.get("text", "")
                        from_user = value.get("from", {})
                        user_id = from_user.get("id")
                        username = from_user.get("username")
                        media = value.get("media", {})
                        media_id = media.get("id")

                        logger.info(f"New comment from @{username} (ID: {user_id}) on media {media_id}: {text}")

                        # Optional: filter by target reel ID if specified
                        if TARGET_REEL_ID and media_id != TARGET_REEL_ID:
                            logger.info(f"Media ID {media_id} does not match target {TARGET_REEL_ID}. Skipping.")
                            continue

                        # Send Auto DM to the commenter
                        if user_id and ACCESS_TOKEN:
                            await send_instagram_dm(user_id, DM_MESSAGE)

                # 2. Handle direct messaging events if any
                for messaging_event in entry.get("messaging", []):
                    sender = messaging_event.get("sender", {}).get("id")
                    message = messaging_event.get("message", {})
                    if sender and message.get("text") and not message.get("is_echo"):
                        logger.info(f"Incoming direct message from {sender}")

        return {"status": "event_processed"}

    except Exception:
        logger.exception("Error processing webhook event")
        return {"status": "error"}


async def send_instagram_dm(recipient_id: str, message_text: str):
    """
    Sends an automated Instagram Direct Message using Meta Graph API
    """
    url = "https://graph.facebook.com/v18.0/me/messages"
    payload = {
        "recipient": {"id": recipient_id},
        "message": {"text": message_text},
        "access_token": ACCESS_TOKEN
    }

    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(url, json=payload)
            res_data = response.json()
            if response.status_code == 200:
                logger.info(f"Successfully sent DM to {recipient_id}: {res_data}")
            else:
                logger.error(f"Failed to send DM to {recipient_id}: {res_data}")
        except Exception as e:
            logger.exception(f"HTTP exception while sending DM: {e}")


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 10000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)
