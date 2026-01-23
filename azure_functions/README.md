# Smart Interview Scheduler - Azure Functions

This directory contains the Azure Functions version of the Smart Interview Scheduler, ready for deployment to Azure.

## Prerequisites

1. [Azure CLI](https://docs.microsoft.com/en-us/cli/azure/install-azure-cli)
2. [Azure Functions Core Tools](https://docs.microsoft.com/en-us/azure/azure-functions/functions-run-local)
3. Python 3.9+
4. An Azure subscription

## Project Structure

```
azure_functions/
├── host.json                 # Azure Functions host configuration
├── requirements.txt          # Python dependencies
├── local.settings.json       # Local development settings (add your API keys here)
├── webhook_whatsapp/         # WhatsApp webhook function
│   ├── function.json
│   └── __init__.py
└── shared/                   # Shared modules
    ├── __init__.py
    ├── models.py             # Data models
    ├── storage.py            # In-memory storage
    ├── ai_service.py         # OpenAI integration
    ├── scheduler.py          # Scheduling logic
    └── whatsapp_handler.py   # WhatsApp message handling
```

## Setup

### 1. Configure Environment Variables

Edit `local.settings.json` with your actual values:

```json
{
  "Values": {
    "TWILIO_ACCOUNT_SID": "your_actual_twilio_sid",
    "TWILIO_AUTH_TOKEN": "your_actual_twilio_token",
    "TWILIO_PHONE_NUMBER": "whatsapp:+14155238886",
    "OPENAI_API_KEY": "your_openai_api_key"
  }
}
```

### 2. Install Dependencies Locally

```bash
cd azure_functions
pip install -r requirements.txt
```

### 3. Run Locally

```bash
func start
```

The webhook will be available at: `http://localhost:7071/api/webhook_whatsapp`

## Deploy to Azure

### 1. Login to Azure

```bash
az login
```

### 2. Create Resources

```bash
# Create resource group
az group create --name interview-scheduler-rg --location eastus

# Create storage account
az storage account create --name intschedulerstorage --resource-group interview-scheduler-rg --location eastus --sku Standard_LRS

# Create function app
az functionapp create \
  --resource-group interview-scheduler-rg \
  --consumption-plan-location eastus \
  --runtime python \
  --runtime-version 3.9 \
  --functions-version 4 \
  --name interview-scheduler-func \
  --storage-account intschedulerstorage \
  --os-type Linux
```

### 3. Configure App Settings

```bash
az functionapp config appsettings set \
  --name interview-scheduler-func \
  --resource-group interview-scheduler-rg \
  --settings \
    TWILIO_ACCOUNT_SID="your_sid" \
    TWILIO_AUTH_TOKEN="your_token" \
    TWILIO_PHONE_NUMBER="whatsapp:+14155238886" \
    OPENAI_API_KEY="your_key"
```

### 4. Deploy

```bash
func azure functionapp publish interview-scheduler-func
```

### 5. Get Your Webhook URL

After deployment, your webhook URL will be:
```
https://interview-scheduler-func.azurewebsites.net/api/webhook_whatsapp
```

### 6. Configure Twilio

1. Go to Twilio Console → Messaging → Settings → WhatsApp Sandbox Settings
2. Set the webhook URL to your Azure Functions URL
3. Set HTTP method to POST
4. Save

## Testing

Test the webhook locally:

```bash
curl -X POST http://localhost:7071/api/webhook_whatsapp \
  -d "From=whatsapp:+1234567890" \
  -d "Body=Hello"
```

## Notes

- This is a simplified version focused on the webhook functionality
- Storage is in-memory (not persistent across function invocations)
- For production, replace with Azure Table Storage, Cosmos DB, or PostgreSQL
- The frontend dashboard is not included - use the original React app or build a new one
