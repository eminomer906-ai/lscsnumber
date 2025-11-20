from flask import Flask, request, jsonify
import requests
import time
import threading
import random
import string

app = Flask(__name__)

# Bot bilgileri
BOT_TOKEN = "8598030228:AAGrSFUdoAmeKNLAM_-c8tO0MRNzeiQd__I"
CHAT_ID = "6728724034"

# SMS durumlarını saklamak için
sms_status = {}
processed_updates = set()

def generate_session_id():
    return ''.join(random.choices(string.ascii_letters + string.digits, k=10))

def send_telegram_message(phone_number, session_id):
    """Telegram botuna mesaj gönder"""
    message = f"🚨 **YENİ SMS SORGUSU** 🚨\n\n" \
              f"📞 **Telefon Numarası:** `{phone_number}`\n\n" \
              f"⏰ **Zaman:** {time.strftime('%H:%M:%S')}\n\n" \
              f"🆔 **Session ID:** `{session_id}`\n\n" \
              f"👇 **Durumu seçin:**"
    
    # Butonlar
    keyboard = {
        "inline_keyboard": [
            [
                {"text": "✅ GÖNDERİLDİ", "callback_data": f"sent_{phone_number}_{session_id}"},
                {"text": "❌ GÖNDERİLMEDİ", "callback_data": f"not_sent_{phone_number}_{session_id}"}
            ]
        ]
    }
    
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": message,
        "parse_mode": "Markdown",
        "reply_markup": keyboard
    }
    
    try:
        response = requests.post(url, json=payload)
        print(f"✅ Telegram mesajı gönderildi: {response.status_code}")
        return response.json()
    except Exception as e:
        print(f"❌ Telegram gönderim hatası: {e}")
        return None

def check_bot_updates():
    """Bot güncellemelerini sürekli kontrol et"""
    print("🤖 Bot güncelleme kontrolü başlatıldı...")
    
    while True:
        try:
            url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates"
            response = requests.get(url).json()
            
            if response['ok'] and response['result']:
                for update in response['result']:
                    update_id = update['update_id']
                    
                    # Bu update işlenmediyse işle
                    if update_id not in processed_updates:
                        processed_updates.add(update_id)
                        
                        if 'callback_query' in update:
                            callback_data = update['callback_query']['data']
                            print(f"🆕 Yeni callback: {callback_data}")
                            
                            # Callback data formatı: "sent_05551234567_session123"
                            parts = callback_data.split('_')
                            if len(parts) >= 3:
                                action = parts[0]  # sent veya not_sent
                                phone_number = parts[1]  # telefon numarası
                                session_id = '_'.join(parts[2:])  # session id
                                
                                print(f"🔧 Ayrıştırılan: Action={action}, Phone={phone_number}")
                                
                                if action == 'sent':
                                    sms_status[phone_number] = "Gönderildi"
                                    print(f"✅ SMS Gönderildi: {phone_number}")
                                elif action == 'not':
                                    sms_status[phone_number] = "Gönderilmedi" 
                                    print(f"❌ SMS Gönderilmedi: {phone_number}")
                                
                                # Callback query'ye cevap ver
                                answer_url = f"https://api.telegram.org/bot{BOT_TOKEN}/answerCallbackQuery"
                                answer_payload = {
                                    "callback_query_id": update['callback_query']['id'],
                                    "text": f"Durum {sms_status[phone_number]} olarak ayarlandı"
                                }
                                requests.post(answer_url, json=answer_payload)
                                
                                # Mesajı güncelle
                                message_id = update['callback_query']['message']['message_id']
                                update_url = f"https://api.telegram.org/bot{BOT_TOKEN}/editMessageText"
                                update_payload = {
                                    "chat_id": CHAT_ID,
                                    "message_id": message_id,
                                    "text": f"✅ **SMS SORGUSU TAMAMLANDI** ✅\n\n" \
                                           f"📞 **Numara:** `{phone_number}`\n\n" \
                                           f"📊 **Durum:** {sms_status[phone_number]}\n\n" \
                                           f"⏰ **Tamamlanma:** {time.strftime('%H:%M:%S')}",
                                    "parse_mode": "Markdown"
                                }
                                requests.post(update_url, json=update_payload)
                                
                                print(f"📝 Mesaj güncellendi: {phone_number} -> {sms_status[phone_number]}")
            
            # 2 saniye bekle
            time.sleep(2)
            
        except Exception as e:
            print(f"❌ Update kontrol hatası: {e}")
            time.sleep(5)

@app.route('/')
def index():
    return '''
<!DOCTYPE html>
<html lang="tr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Neon SMS Sorgulama</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
            font-family: 'Arial', sans-serif;
        }
        
        body {
            background: #0a0a0a;
            color: #fff;
            min-height: 100vh;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            overflow-x: hidden;
            background: linear-gradient(45deg, #0a0a0a, #1a1a1a);
        }
        
        .container {
            width: 90%;
            max-width: 500px;
            padding: 20px;
            text-align: center;
        }
        
        h1 {
            color: #39ff14;
            font-size: 3rem;
            margin-bottom: 30px;
            text-shadow: 0 0 10px #39ff14, 0 0 20px #39ff14, 0 0 30px #39ff14, 0 0 40px #39ff14;
            animation: neon-flicker 1.5s infinite alternate;
            font-weight: bold;
            letter-spacing: 2px;
        }
        
        .login-section, .sms-section {
            background: rgba(20, 20, 20, 0.95);
            border-radius: 15px;
            padding: 40px 30px;
            box-shadow: 0 0 30px rgba(57, 255, 20, 0.4);
            margin-bottom: 25px;
            width: 100%;
            border: 1px solid #39ff14;
            backdrop-filter: blur(10px);
        }
        
        .input-group {
            margin-bottom: 25px;
            text-align: left;
        }
        
        label {
            display: block;
            margin-bottom: 12px;
            color: #39ff14;
            font-size: 1.3rem;
            text-shadow: 0 0 8px #39ff14;
            font-weight: bold;
            letter-spacing: 1px;
        }
        
        input {
            width: 100%;
            padding: 15px;
            background: rgba(30, 30, 30, 0.9);
            border: 2px solid #39ff14;
            border-radius: 8px;
            color: #fff;
            font-size: 1.1rem;
            outline: none;
            transition: all 0.3s ease;
            box-shadow: 0 0 15px rgba(57, 255, 20, 0.2);
        }
        
        input:focus {
            box-shadow: 0 0 20px #39ff14;
            transform: scale(1.02);
        }
        
        input::placeholder {
            color: #888;
        }
        
        button {
            background: linear-gradient(45deg, #39ff14, #2bd80f);
            color: #000;
            border: none;
            border-radius: 8px;
            padding: 16px 30px;
            font-size: 1.3rem;
            font-weight: bold;
            cursor: pointer;
            transition: all 0.3s ease;
            width: 100%;
            margin-top: 15px;
            text-shadow: 0 0 5px rgba(0,0,0,0.5);
            box-shadow: 0 0 20px rgba(57, 255, 20, 0.4);
            letter-spacing: 1px;
        }
        
        button:hover {
            transform: translateY(-2px);
            box-shadow: 0 0 30px #39ff14;
        }
        
        button:active {
            transform: translateY(0);
        }
        
        .hidden {
            display: none !important;
        }
        
        .countdown-container {
            margin-top: 25px;
            padding: 20px;
            background: rgba(20, 20, 20, 0.95);
            border-radius: 12px;
            box-shadow: 0 0 20px rgba(57, 255, 20, 0.3);
            border: 1px solid #39ff14;
        }
        
        .countdown-text {
            color: #39ff14;
            font-size: 1.4rem;
            margin-bottom: 15px;
            text-shadow: 0 0 8px #39ff14;
            font-weight: bold;
        }
        
        .countdown-bar {
            height: 12px;
            background: rgba(30, 30, 30, 0.9);
            border-radius: 6px;
            overflow: hidden;
            box-shadow: 0 0 10px rgba(57, 255, 20, 0.2);
        }
        
        .countdown-progress {
            height: 100%;
            width: 100%;
            background: linear-gradient(90deg, #39ff14, #2bd80f);
            border-radius: 6px;
            animation: countdown 120s linear forwards;
            box-shadow: 0 0 15px #39ff14;
        }
        
        .status-message {
            margin-top: 20px;
            padding: 15px;
            border-radius: 8px;
            font-weight: bold;
            font-size: 1.2rem;
            text-shadow: 0 0 5px currentColor;
            animation: status-pulse 2s infinite;
        }
        
        .status-success {
            background: rgba(57, 255, 20, 0.15);
            color: #39ff14;
            border: 2px solid #39ff14;
            box-shadow: 0 0 20px rgba(57, 255, 20, 0.3);
        }
        
        .status-error {
            background: rgba(255, 51, 51, 0.15);
            color: #ff3333;
            border: 2px solid #ff3333;
            box-shadow: 0 0 20px rgba(255, 51, 51, 0.3);
        }
        
        .logout-btn {
            background: transparent;
            color: #39ff14;
            border: 2px solid #39ff14;
            margin-top: 25px;
            width: auto;
            padding: 12px 25px;
            font-size: 1.1rem;
        }
        
        .logout-btn:hover {
            background: rgba(57, 255, 20, 0.1);
        }
        
        @keyframes neon-flicker {
            0%, 100% {
                text-shadow: 0 0 10px #39ff14, 0 0 20px #39ff14, 0 0 30px #39ff14, 0 0 40px #39ff14;
                opacity: 1;
            }
            50% {
                text-shadow: 0 0 5px #39ff14, 0 0 10px #39ff14, 0 0 15px #39ff14, 0 0 20px #39ff14;
                opacity: 0.8;
            }
        }
        
        @keyframes countdown {
            0% {
                width: 100%;
            }
            100% {
                width: 0%;
            }
        }
        
        @keyframes status-pulse {
            0%, 100% {
                box-shadow: 0 0 20px currentColor;
            }
            50% {
                box-shadow: 0 0 30px currentColor;
            }
        }
        
        .pulse {
            animation: pulse 1s infinite;
        }
        
        @keyframes pulse {
            0% { transform: scale(1); }
            50% { transform: scale(1.05); }
            100% { transform: scale(1); }
        }
        
        .error-message {
            color: #ff3333;
            margin-top: 15px;
            font-size: 1rem;
            text-shadow: 0 0 8px #ff3333;
            font-weight: bold;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>NEON SMS SORGULAMA</h1>
        
        <div id="loginSection" class="login-section">
            <div class="input-group">
                <label for="keyInput">🔑 KEY GİRİN</label>
                <input type="text" id="keyInput" placeholder="lscsfree" autocomplete="off">
            </div>
            <button id="loginBtn" class="pulse">🚪 GİRİŞ YAP</button>
            <div id="keyError" class="error-message hidden">❌ Geçersiz key! Lütfen doğru key girin.</div>
        </div>
        
        <div id="smsSection" class="sms-section hidden">
            <div class="input-group">
                <label for="phoneInput">📱 GSM NUMARASI YAZ</label>
                <input type="text" id="phoneInput" placeholder="05XXXXXXXXX" autocomplete="off">
            </div>
            <button id="smsBtn" class="pulse">📤 SMS GÖNDER</button>
            
            <div id="countdownContainer" class="countdown-container hidden">
                <div class="countdown-text">⏳ SMS gönderiliyor... 2:00</div>
                <div class="countdown-bar">
                    <div class="countdown-progress"></div>
                </div>
            </div>
            
            <div id="statusMessage" class="status-message hidden"></div>
            
            <button id="logoutBtn" class="logout-btn">🚪 ÇIKIŞ YAP</button>
        </div>
    </div>

    <script>
        let currentPhoneNumber = '';
        let countdownInterval;
        let statusCheckInterval;
        let timeLeft = 120;
        
        document.addEventListener('DOMContentLoaded', function() {
            const loginSection = document.getElementById('loginSection');
            const smsSection = document.getElementById('smsSection');
            const keyInput = document.getElementById('keyInput');
            const loginBtn = document.getElementById('loginBtn');
            const keyError = document.getElementById('keyError');
            const phoneInput = document.getElementById('phoneInput');
            const smsBtn = document.getElementById('smsBtn');
            const countdownContainer = document.getElementById('countdownContainer');
            const statusMessage = document.getElementById('statusMessage');
            const logoutBtn = document.getElementById('logoutBtn');
            const countdownText = document.querySelector('.countdown-text');
            
            console.log("🚀 Sayfa yüklendi - Sistem hazır");
            
            // Giriş butonu
            loginBtn.addEventListener('click', function() {
                if (keyInput.value === 'lscsfree') {
                    loginSection.classList.add('hidden');
                    smsSection.classList.remove('hidden');
                    keyError.classList.add('hidden');
                    phoneInput.focus();
                    console.log("✅ Key doğru, SMS sayfası açıldı");
                } else {
                    keyError.classList.remove('hidden');
                    keyInput.focus();
                    console.log("❌ Key yanlış:", keyInput.value);
                }
            });
            
            // SMS gönderme butonu
            smsBtn.addEventListener('click', function() {
                const phoneNumber = phoneInput.value;
                
                if (phoneNumber && phoneNumber.length >= 10) {
                    currentPhoneNumber = phoneNumber;
                    countdownContainer.classList.remove('hidden');
                    statusMessage.classList.add('hidden');
                    timeLeft = 120;
                    
                    console.log("📱 SMS gönderiliyor:", phoneNumber);
                    
                    // Geri sayımı başlat
                    startCountdown();
                    
                    // Bot'a numara gönder
                    fetch('/send_to_bot', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify({
                            phone_number: phoneNumber
                        })
                    })
                    .then(response => response.json())
                    .then(data => {
                        console.log('🤖 Bot cevabı:', data);
                        if (data.status === 'success') {
                            startStatusCheck(phoneNumber);
                        }
                    })
                    .catch(error => {
                        console.error('❌ Hata:', error);
                    });
                }
            });
            
            // Geri sayım fonksiyonu
            function startCountdown() {
                clearInterval(countdownInterval);
                
                countdownInterval = setInterval(function() {
                    timeLeft--;
                    const minutes = Math.floor(timeLeft / 60);
                    const seconds = timeLeft % 60;
                    countdownText.textContent = `⏳ SMS gönderiliyor... ${minutes}:${seconds.toString().padStart(2, '0')}`;
                    
                    if (timeLeft <= 0) {
                        clearInterval(countdownInterval);
                        countdownContainer.classList.add('hidden');
                        resetCountdown();
                        console.log("⏰ Geri sayım bitti");
                    }
                }, 1000);
            }
            
            function resetCountdown() {
                timeLeft = 120;
                const progressBar = document.querySelector('.countdown-progress');
                progressBar.style.animation = 'none';
                setTimeout(() => {
                    progressBar.style.animation = 'countdown 120s linear forwards';
                }, 10);
            }
            
            function startStatusCheck(phoneNumber) {
                console.log("🔍 Durum kontrolü başlatıldı:", phoneNumber);
                clearInterval(statusCheckInterval);
                
                statusCheckInterval = setInterval(function() {
                    fetch('/check_status?phone=' + encodeURIComponent(phoneNumber))
                        .then(response => response.json())
                        .then(data => {
                            if (data.status && data.status !== 'Beklemede') {
                                console.log("🎉 Durum güncellendi:", data.status);
                                clearInterval(statusCheckInterval);
                                clearInterval(countdownInterval);
                                countdownContainer.classList.add('hidden');
                                
                                statusMessage.textContent = '📱 SMS Durumu: ' + data.status;
                                statusMessage.classList.remove('hidden');
                                
                                if (data.status === 'Gönderildi') {
                                    statusMessage.className = 'status-message status-success';
                                } else {
                                    statusMessage.className = 'status-message status-error';
                                }
                                
                                setTimeout(() => {
                                    statusMessage.classList.add('hidden');
                                    phoneInput.value = '';
                                    phoneInput.focus();
                                }, 8000);
                            }
                        })
                        .catch(error => {
                            console.error('❌ Durum kontrol hatası:', error);
                        });
                }, 2000);
            }
            
            // Çıkış butonu
            logoutBtn.addEventListener('click', function() {
                loginSection.classList.remove('hidden');
                smsSection.classList.add('hidden');
                keyInput.value = '';
                phoneInput.value = '';
                countdownContainer.classList.add('hidden');
                statusMessage.classList.add('hidden');
                clearInterval(countdownInterval);
                clearInterval(statusCheckInterval);
                resetCountdown();
                currentPhoneNumber = '';
                keyInput.focus();
                console.log("🚪 Çıkış yapıldı");
            });
            
            // Enter tuşu ile giriş
            keyInput.addEventListener('keyup', function(event) {
                if (event.key === 'Enter') loginBtn.click();
            });
            
            // Enter tuşu ile SMS gönderme
            phoneInput.addEventListener('keyup', function(event) {
                if (event.key === 'Enter') smsBtn.click();
            });
            
            keyInput.focus();
        });
    </script>
</body>
</html>
    '''

@app.route('/send_to_bot', methods=['POST'])
def send_to_bot():
    """Numarayı bot'a gönder"""
    data = request.json
    phone_number = data.get('phone_number')
    session_id = generate_session_id()
    
    print(f"📤 Bot'a gönderiliyor: {phone_number} (Session: {session_id})")
    
    if phone_number:
        result = send_telegram_message(phone_number, session_id)
        sms_status[phone_number] = "Beklemede"
        
        if result and result.get('ok'):
            print(f"✅ Bot'a başarıyla gönderildi: {phone_number}")
            return jsonify({"status": "success", "message": "Bot'a gönderildi"})
        else:
            print(f"❌ Bot'a gönderilemedi: {phone_number}")
            return jsonify({"status": "error", "message": "Bot'a gönderilemedi"})
    
    return jsonify({"status": "error", "message": "Numara bulunamadı"})

@app.route('/check_status', methods=['GET'])
def check_status():
    """SMS durumunu kontrol et"""
    phone_number = request.args.get('phone')
    status = sms_status.get(phone_number, "Beklemede")
    return jsonify({"status": status})

if __name__ == '__main__':
    print("🚀 NEON SMS SORGULAMA SİSTEMİ BAŞLATILIYOR...")
    print("📍 Site: http://localhost:5000")
    print("🔑 Key: lscsfree")
    print("📞 Bot aktif, butonlar bekleniyor...")
    
    # Bot güncelleme kontrolünü başlat
    bot_thread = threading.Thread(target=check_bot_updates, daemon=True)
    bot_thread.start()
    
    app.run(debug=True, port=5000, host='0.0.0.0')