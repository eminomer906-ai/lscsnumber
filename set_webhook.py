import requests

BOT_TOKEN = "8598030228:AAGrSFUdoAmeKNLAM_-c8tO0MRNzeiQd__I"

# Önce ngrok kur
# ngrok http 5000
# çıkan https URL'yi buraya yapıştır
WEBHOOK_URL = "https://your-ngrok-url.ngrok.io/webhook"

response = requests.get(f"https://api.telegram.org/bot{BOT_TOKEN}/setWebhook?url={WEBHOOK_URL}")
print("Webhook ayarlandı:", response.json())