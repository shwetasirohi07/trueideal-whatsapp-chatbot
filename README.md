# WhatsApp Chatbot for True Ideal Real Estate

AI-powered WhatsApp assistant for Dubai real estate inquiries using FastAPI and Azure OpenAI.

## Features

- WhatsApp Business API integration
- Azure OpenAI GPT integration
- Main menu & market updates
- Human handover
- Message routing

## Local Setup

```bash
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env
uvicorn main:app --reload --port 8000
```

Server runs at `http://localhost:8000`

Webhook endpoint: `http://localhost:8000/webhook`

## Environment Variables

```
WHATSAPP_TOKEN=<meta_access_token>
PHONE_NUMBER_ID=<whatsapp_phone_id>
VERIFY_TOKEN=trueideal_verify_123
AZURE_OPENAI_ENDPOINT=<azure_endpoint>
AZURE_OPENAI_API_KEY=<azure_key>
AZURE_OPENAI_API_VERSION=2025-01-01-preview
AZURE_OPENAI_DEPLOYMENT=<deployment_name>
TEAM_PHONE=971XXXXXXXXX
```

## Deployment on Railway

1. Push to GitHub
2. Connect Railway to GitHub
3. Add environment variables
4. Deploy
5. Use Railway URL in Meta Business Manager

## API Endpoints

- `GET /webhook` - Webhook verification
- `POST /webhook` - Receive WhatsApp messages
