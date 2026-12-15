# Instagram Auto DM Bot 🤖💬

Yeh bot Instagram reels par aane wale comments ko detect karke automatically users ke DM mein aapka custom link / message bhejta hai. Yeh 24/7 live rehta hai.

---

## 🚀 Step-by-Step Setup Guide

### Step 1: Instagram & Facebook Page Connection
1. Apne Instagram Account ko ek **Facebook Page** ke sath **Professional/Business** account mein link karein.
2. Facebook Developer Account (`developers.facebook.com`) par jaakar ek **App** create karein (Type: **Business**).

### Step 2: Meta Graph API & Webhook Configuration
1. Meta App Dashboard mein **Instagram Graph API** aur **Webhooks** product add karein.
2. Webhook Callback URL mein apne deployed server ka URL dein (jaise `https://your-app.onrender.com/webhook`).
3. Verify Token mein wahi token set karein jo aapne `.env` mein rakha hai (e.g. `autodm_secure_verify_token_123`).
4. **`instagram`** subscription mein **`comments`** event ko subscribe karein.

### Step 3: Environment Variables (.env)
Apne server par ya environment variables mein yeh keys set karein:
- `VERIFY_TOKEN`: `autodm_secure_verify_token_123`
- `ACCESS_TOKEN`: Aapka Meta Page Access Token (Instagram Graph API Token)
- `TARGET_REEL_ID`: (Optional) Jis specific Reel ID par Auto DM chalana hai uska ID. Agar blank chhodenge toh sabhi reels ke comments par reply karega.
- `DM_MESSAGE`: "Hey! Thanks for commenting. Here is your link: https://yourlink.com"

### Step 4: 24/7 Deployment (Render / Railway / VPS)
1. Is repository ko apne GitHub par push karein.
2. **Render.com** ya **Railway.app** par naya Web Service create karein aur is GitHub repository ko connect karein.
3. Build Command: `pip install -r requirements.txt`
4. Start Command: `gunicorn app:app`
5. Environment variables add karein.
6. Aapka bot ab **24/7 permanently active** ho jayega!
