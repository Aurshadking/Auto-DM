
import os
import logging
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import PlainTextResponse

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("instagram-auto-dm")

app = FastAPI(title="Instagram AI Auto DM")

VERIFY_TOKEN = os.getenv("VERIFY_TOKEN", "")


@app.get("/")
async def home():
    return {
        "status": "online",
        "service": "Instagram Auto DM",
        "message": "Webhook server is running"
    }


@app.get("/webhook")
async def verify_webhook(request: Request):
    mode = request.query_params.get("hub.mode")
    token = request.query_params.get("hub.verify_token")
    challenge = request.query_params.get("hub.challenge")

    if mode == "subscribe" and token == VERIFY_TOKEN and challenge:
        return PlainTextResponse(challenge)

    raise HTTPException(status_code=403, detail="Verification failed")


@app.post("/webhook")
async def receive_webhook(request: Request):
    try:
        data = await request.json()
        logger.info("Instagram webhook event received")

        for entry in data.get("entry", []):
            for event in entry.get("messaging", []):
                message = event.get("message", {})
                sender = event.get("sender", {}).get("id")
                text = message.get("text", "")

                if sender and text and not message.get("is_echo"):
                    logger.info("Incoming Instagram message received")

        return {"status": "received"}

    except Exception:
        logger.exception("Webhook processing error")
        return {"status": "error"}, 200


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", 10000)))
