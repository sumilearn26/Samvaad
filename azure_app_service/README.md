# Smart Interview Scheduler - Azure App Service Deployment

This guide will help you deploy the complete app (frontend + backend + webhook) to Azure App Service.

## Prerequisites

1. [Azure CLI](https://docs.microsoft.com/en-us/cli/azure/install-azure-cli)
2. [Node.js](https://nodejs.org/) (for building frontend)
3. An Azure subscription

## Quick Deployment Steps

### 1. Prepare the Package

First, build the frontend and copy all files:

```bash
# On your local machine, after downloading from Replit:

# Build frontend
cd client
npm install
npm run build
cd ..

# Copy built frontend to server's static folder
cp -r client/dist server/static
```

### 2. Create Azure Resources

```bash
# Login to Azure
az login

# Create resource group
az group create --name interview-scheduler-rg --location eastus

# Create App Service plan (B1 is cheapest production tier)
az appservice plan create \
  --name interview-scheduler-plan \
  --resource-group interview-scheduler-rg \
  --sku B1 \
  --is-linux

# Create Web App
az webapp create \
  --resource-group interview-scheduler-rg \
  --plan interview-scheduler-plan \
  --name interview-scheduler-app \
  --runtime "PYTHON:3.11"
```

### 3. Configure Environment Variables

```bash
az webapp config appsettings set \
  --resource-group interview-scheduler-rg \
  --name interview-scheduler-app \
  --settings \
    TWILIO_ACCOUNT_SID="your_twilio_sid" \
    TWILIO_AUTH_TOKEN="your_twilio_token" \
    TWILIO_PHONE_NUMBER="whatsapp:+14155238886" \
    OPENAI_API_KEY="your_openai_api_key" \
    SCM_DO_BUILD_DURING_DEPLOYMENT="true"
```

### 4. Configure Startup Command

```bash
az webapp config set \
  --resource-group interview-scheduler-rg \
  --name interview-scheduler-app \
  --startup-file "gunicorn -w 4 -k uvicorn.workers.UvicornWorker server.main:app --bind 0.0.0.0:8000"
```

### 5. Deploy the Code

Create a zip file with the server code and deploy:

```bash
# Create deployment package
zip -r deploy.zip server/ requirements.txt

# Deploy
az webapp deployment source config-zip \
  --resource-group interview-scheduler-rg \
  --name interview-scheduler-app \
  --src deploy.zip
```

### 6. Get Your App URL

Your app will be available at:
```
https://interview-scheduler-app.azurewebsites.net
```

### 7. Configure Twilio Webhook

1. Go to Twilio Console → Messaging → Settings → WhatsApp Sandbox Settings
2. Set webhook URL to:
   ```
   https://interview-scheduler-app.azurewebsites.net/api/webhook/whatsapp
   ```
3. Set HTTP method to POST
4. Save

## Alternative: Deploy via GitHub

1. Push your code to a GitHub repository
2. In Azure Portal, go to your Web App → Deployment Center
3. Connect to your GitHub repository
4. Azure will automatically deploy when you push changes

## Files to Include in Deployment

```
your-deployment-folder/
├── server/
│   ├── __init__.py
│   ├── main.py
│   ├── models.py
│   ├── storage.py
│   ├── ai_service.py
│   ├── scheduler.py
│   ├── whatsapp.py
│   └── static/          # Built frontend files (from client/dist)
│       ├── index.html
│       └── assets/
├── requirements.txt
└── startup.sh
```

## Troubleshooting

### Check Logs
```bash
az webapp log tail --resource-group interview-scheduler-rg --name interview-scheduler-app
```

### Restart App
```bash
az webapp restart --resource-group interview-scheduler-rg --name interview-scheduler-app
```

### View App Settings
```bash
az webapp config appsettings list --resource-group interview-scheduler-rg --name interview-scheduler-app
```

## Cost Estimate

- App Service B1 plan: ~$13/month
- You can use F1 (Free) tier for testing but it has limitations

## Production Considerations

1. **Storage**: The current app uses in-memory storage. For production, add:
   - Azure PostgreSQL Database, or
   - Azure Cosmos DB

2. **Scaling**: B1 plan supports manual scaling. Upgrade to S1+ for auto-scaling.

3. **Custom Domain**: You can add a custom domain in Azure Portal → Custom domains

4. **SSL**: Azure provides free SSL certificates for *.azurewebsites.net domains
