import os
import requests
from fastapi import FastAPI, Request
from fastapi.responses import PlainTextResponse
from dotenv import load_dotenv
from openai import AzureOpenAI

load_dotenv()

app = FastAPI()

WHATSAPP_TOKEN = os.getenv("WHATSAPP_TOKEN")
PHONE_NUMBER_ID = os.getenv("PHONE_NUMBER_ID")
VERIFY_TOKEN = os.getenv("VERIFY_TOKEN")
TEAM_PHONE = os.getenv("TEAM_PHONE")

client = AzureOpenAI(
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    api_version=os.getenv("AZURE_OPENAI_API_VERSION"),
)

AZURE_DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT")

user_sessions = {}


def missing_env_vars():
    required = [
        "WHATSAPP_TOKEN",
        "PHONE_NUMBER_ID",
        "VERIFY_TOKEN",
        "AZURE_OPENAI_ENDPOINT",
        "AZURE_OPENAI_API_KEY",
        "AZURE_OPENAI_API_VERSION",
        "AZURE_OPENAI_DEPLOYMENT",
        "TEAM_PHONE",
    ]
    missing = []
    for name in required:
        value = (os.getenv(name) or "").strip()
        if not value or value.startswith("PASTE_"):
            missing.append(name)
    return missing


@app.on_event("startup")
async def startup_check():
    missing = missing_env_vars()
    if missing:
        print("Startup warning: missing environment variables:", ", ".join(missing))
    else:
        print("Startup check: all required environment variables are present")


@app.get("/health")
async def health_check():
    missing = missing_env_vars()
    return {
        "status": "ok" if not missing else "config_error",
        "missing_env": missing,
    }


def send_whatsapp_message(to, message):
    if not WHATSAPP_TOKEN or not PHONE_NUMBER_ID:
        print("WhatsApp send skipped: missing WHATSAPP_TOKEN or PHONE_NUMBER_ID")
        return

    url = f"https://graph.facebook.com/v20.0/{PHONE_NUMBER_ID}/messages"

    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json",
    }

    data = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "text",
        "text": {"body": message},
    }

    try:
        response = requests.post(url, headers=headers, json=data, timeout=30)
        print("WhatsApp API response:", response.status_code, response.text)
        response.raise_for_status()
    except Exception as e:
        print("WhatsApp send error:", e)


def main_menu():
    return """
🏙️ Welcome to True Ideal Real Estate

Please choose an option:

1️⃣ Buy Property
2️⃣ Rent Property
3️⃣ Sell My Property
4️⃣ List My Property for Rent
5️⃣ Off-Plan Projects
6️⃣ Ready-to-Move Properties
7️⃣ Luxury Villas & Mansions
8️⃣ Apartments & Studios
9️⃣ Commercial Properties
🔟 Payment Plans & Offers

11️⃣ Book a Viewing
12️⃣ Get Brochure & Floor Plans
13️⃣ Investment Advice
14️⃣ Golden Visa Assistance
15️⃣ Mortgage Assistance
16️⃣ Property Management
17️⃣ Holiday Homes
18️⃣ Latest Dubai Launches
19️⃣ Best Areas in Dubai
20️⃣ Dubai Market Updates

21️⃣ Connect with Sales Team
22️⃣ Request Callback
23️⃣ Speak in English
24️⃣ Speak in Hindi
25️⃣ Speak in Arabic

Or type your question directly.
"""


def market_menu():
    return """
📊 Dubai Real Estate Market Updates

Choose one:

1️⃣ Current Market Status
2️⃣ Best Investment Areas
3️⃣ Rental Yield & ROI
4️⃣ Off-Plan vs Ready
5️⃣ Luxury Market Trends
6️⃣ Mortgage Updates
7️⃣ Golden Visa Updates
8️⃣ Price Trends
9️⃣ Upcoming Mega Projects
🔟 Is It a Good Time to Invest?
"""


def human_handover():
    return """
I'm connecting you with our property advisor now.

Please share:
• Your name
• Budget
• Preferred area
• Buy / Rent / Sell
• Best time for callback

Our team will contact you shortly.
"""


def ai_reply(user_message):
    system_prompt = """
You are a professional WhatsApp assistant for True Ideal Real Estate in Dubai.
Help users with buying, renting, selling, off-plan projects, payment plans, ROI, Golden Visa, DLD fees, areas, and property enquiries.
Be polite, short, clear, and sales-friendly.
If the user asks for personal advice or wants to book, collect name, phone, budget, area, and connect to human advisor.
Never invent fake property prices, fake phone numbers, or fake project details.
"""

    try:
        response = client.chat.completions.create(
            model=AZURE_DEPLOYMENT,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
            temperature=0.4,
            max_tokens=350,
        )
        return response.choices[0].message.content
    except Exception as e:
        print("AI error:", e)
        return human_handover()


def handle_message(phone, text):
    text = text.strip().lower()

    if text in ["hi", "hello", "hey", "start", "menu"]:
        return main_menu()

    if text in ["1", "buy", "buy property"]:
        return """
Great. You are interested in buying a property.

Please share:
1. Budget
2. Preferred area
3. Apartment or villa
4. Bedrooms
5. Ready or off-plan
6. Cash or mortgage
"""

    if text in ["2", "rent", "rent property"]:
        return """
Sure. Please share your rental requirement:

1. Budget per year
2. Preferred area
3. Apartment or villa
4. Bedrooms
5. Move-in date
6. Family or individual
"""

    if text in ["3", "sell", "sell my property"]:
        return """
We can help you sell your property.

Please share:
1. Property location
2. Building/project name
3. Size
4. Bedrooms
5. Expected selling price
6. Is it rented or vacant?
"""

    if text in ["5", "offplan", "off-plan", "off-plan projects"]:
        return """
We have off-plan options from leading Dubai developers.

Please share:
1. Budget
2. Preferred location
3. Apartment / villa / townhouse
4. Investment or self-use
5. Preferred payment plan
"""

    if text in ["20", "market", "dubai market", "market updates"]:
        return market_menu()

    if text in ["21", "22", "agent", "advisor", "callback", "call me", "human"]:
        return human_handover()

    return ai_reply(text)


@app.get("/webhook")
async def verify_webhook(request: Request):
    params = dict(request.query_params)

    if (
        params.get("hub.mode") == "subscribe"
        and params.get("hub.verify_token") == VERIFY_TOKEN
    ):
        return PlainTextResponse(content=params.get("hub.challenge"), status_code=200)

    return {"error": "Verification failed"}


@app.post("/webhook")
async def receive_message(request: Request):
    try:
        data = await request.json()
    except Exception as e:
        print("Invalid webhook JSON:", e)
        return {"status": "invalid json"}

    print("Incoming:", data)

    try:
        entry = (data.get("entry") or [{}])[0]
        changes = (entry.get("changes") or [{}])[0]
        value = changes.get("value", {})

        if "messages" not in value:
            return {"status": "no message"}

        message = value["messages"][0]
        phone = message.get("from")
        msg_type = message.get("type")

        if not phone:
            return {"status": "no sender"}

        if msg_type == "text":
            text = message.get("text", {}).get("body", "")
            if text.strip():
                reply = handle_message(phone, text)
                send_whatsapp_message(phone, reply)
        else:
            send_whatsapp_message(
                phone,
                "Thanks for your message. Please send text so I can assist you quickly.",
            )

    except Exception as e:
        print("Webhook error:", e)

    return {"status": "ok"}
