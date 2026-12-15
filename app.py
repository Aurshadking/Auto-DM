import os
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

# Environment variables se credentials lenge
VERIFY_TOKEN = os.environ.get("VERIFY_TOKEN", "autodm_secure_verify_token_123")
ACCESS_TOKEN = os.environ.get("ACCESS_TOKEN", "YOUR_INSTAGRAM_ACCESS_TOKEN")
TARGET_REEL_ID = os.environ.get("TARGET_REEL_ID", "")  # Optional: specific reel ID filter
DM_MESSAGE = os.environ.get("DM_MESSAGE", "Hey! Thanks for commenting. Here is your link: https://yourlink.com")

@app.route("/", methods=["GET"])
def home():
    return jsonify({"status": "Auto DM Bot is running 24/7!", "target_reel": TARGET_REEL_ID})

# 1. Meta Webhook Verification (GET request)
@app.route("/webhook", methods=["GET"])
def verify_webhook():
    mode = request.args.get("hub.mode")
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")

    if mode and token:
        if mode == "subscribe" and token == VERIFY_TOKEN:
            print("WEBHOOK_VERIFIED")
            return challenge, 200
        else:
            return "Verification token mismatch", 403
    return "Invalid verification request", 400

# 2. Receive Comments and Send Auto DM (POST request)
@app.route("/webhook", methods=["POST"])
def handle_webhook():
    data = request.json
    print("Received webhook event:", data)

    try:
        # Check if the event is from Instagram comments/messaging
        if data.get("object") == "instagram":
            for entry in data.get("entry", []):
                for change in entry.get("changes", []):
                    # Check if it's a comment field
                    if change.get("field") == "comments":
                        value = change.get("value", {})
                        comment_id = value.get("id")
                        text = value.get("text", "")
                        from_user = value.get("from", {})
                        user_id = from_user.get("id")
                        username = from_user.get("username")
                        media = value.get("media", {})
                        media_id = media.get("id")

                        print(f"New comment from @{username} on media {media_id}: {text}")

                        # Optional: filter by target reel ID if specified
                        if TARGET_REEL_ID and media_id != TARGET_REEL_ID:
                            print(f"Media ID {media_id} does not match target reel {TARGET_REEL_ID}. Skipping.")
                            continue

                        # Send Direct Message to the user
                        if user_id:
                            send_instagram_dm(user_id, DM_MESSAGE)

        return jsonify({"status": "EVENT_RECEIVED"}), 200
    except Exception as e:
        print(f"Error handling webhook: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500

def send_instagram_dm(recipient_id, message_text):
    """
    Sends a Direct Message using Instagram Graph API / Meta Messenger API for Instagram
    """
    url = f"https://graph.facebook.com/v18.0/me/messages"
    
    payload = {
        "recipient": {"id": recipient_id},
        "message": {"text": message_text},
        "access_token": ACCESS_TOKEN
    }
    
    headers = {"Content-Type": "application/json"}
    
    try:
        response = requests.post(url, json=payload, headers=headers)
        res_data = response.json()
        if response.status_code == 200:
            print(f"Successfully sent DM to {recipient_id}: {res_data}")
        else:
            print(f"Failed to send DM to {recipient_id}: {res_data}")
    except Exception as e:
        print(f"Exception while sending DM: {e}")

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
