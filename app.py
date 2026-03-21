# ============================
#  NaDaR System Bot - Facebook Messenger
#  مطور النظام: @nnnnnnnnnr
#  حقوق محفوظة 2025
# ============================

from flask import Flask, request, jsonify
import requests
import threading
import os

app = Flask(__name__)

# ======= إعدادات - غيّر هذه القيم =======
PAGE_ACCESS_TOKEN = "ضع_توكن_صفحة_فيسبوك_هنا"
VERIFY_TOKEN = "nadar_secret_2025"   # أي كلمة سرية تختارها
NADAR_API_ENDPOINT = "https://viscodev.x10.mx/wormdeep/api.php"
# ==========================================

nadarUserData = {}  # لحفظ بيانات المستخدمين مؤقتاً

LANGUAGES = ["Python", "JavaScript", "PHP", "Java", "C++", "C#", "Go", "Rust", "Ruby", "Swift"]

def nadarGetFileExt(lang):
    return {
        "Python": "py", "JavaScript": "js", "PHP": "php",
        "Java": "java", "C++": "cpp", "C#": "cs",
        "Go": "go", "Rust": "rs", "Ruby": "rb", "Swift": "swift"
    }.get(lang, "txt")

# ===== إرسال رسالة نصية =====
def send_message(recipient_id, text):
    url = f"https://graph.facebook.com/v18.0/me/messages?access_token={PAGE_ACCESS_TOKEN}"
    payload = {
        "recipient": {"id": recipient_id},
        "message": {"text": text}
    }
    requests.post(url, json=payload)

# ===== إرسال أزرار Quick Reply (اختيار لغة) =====
def send_language_buttons(recipient_id):
    quick_replies = []
    for lang in LANGUAGES:
        quick_replies.append({
            "content_type": "text",
            "title": lang,
            "payload": f"LANG_{lang}"
        })
    url = f"https://graph.facebook.com/v18.0/me/messages?access_token={PAGE_ACCESS_TOKEN}"
    payload = {
        "recipient": {"id": recipient_id},
        "message": {
            "text": "اختر لغة البرمجة:",
            "quick_replies": quick_replies
        }
    }
    requests.post(url, json=payload)

# ===== إرسال أزرار رئيسية =====
def send_main_menu(recipient_id):
    url = f"https://graph.facebook.com/v18.0/me/messages?access_token={PAGE_ACCESS_TOKEN}"
    payload = {
        "recipient": {"id": recipient_id},
        "message": {
            "attachment": {
                "type": "template",
                "payload": {
                    "template_type": "button",
                    "text": (
                        "هلا بعمري! مع NaDaR System صار بإمكانك تولّد أكوادك بسهولة.\n"
                        "تجربة مجانية بالكامل وما تتوقف، استمتع بالشغل.\n"
                        "كل كود مرتب وواضح، جاهز للاستخدام فورًا."
                    ),
                    "buttons": [
                        {"type": "postback", "title": "صنع الأحلام 🚀", "payload": "DREAM"},
                        {"type": "postback", "title": "التعليمات 📖", "payload": "HELP"},
                        {"type": "postback", "title": "المطور 👤", "payload": "DEV"}
                    ]
                }
            }
        }
    }
    requests.post(url, json=payload)

# ===== توليد الكود من API =====
def nadarGenerateCode(user_text):
    payload = {"messages": [{"role": "user", "content": user_text}]}
    try:
        response = requests.post(NADAR_API_ENDPOINT, json=payload, timeout=120)
        data = response.json()
        if data.get("status") == "success":
            return {"success": True, "response": data.get("response", "")}
        else:
            return {"success": False, "error": data.get("error", "خطأ غير متوقع")}
    except Exception as e:
        return {"success": False, "error": str(e)}

# ===== معالجة الطلب في خيط منفصل =====
def process_code_request(sender_id, user_text, lang):
    send_message(sender_id, f"⏳ جاري توليد كود {lang}، انتظر لحظة...")
    result = nadarGenerateCode(user_text)
    if result["success"]:
        code = result["response"]
        # فيسبوك يقبل حتى 2000 حرف في الرسالة
        if len(code) <= 1800:
            send_message(sender_id, f"✅ الكود جاهز ({lang}):\n\n```\n{code}\n```")
        else:
            # تقسيم الكود لأجزاء
            chunks = [code[i:i+1800] for i in range(0, len(code), 1800)]
            send_message(sender_id, f"✅ الكود جاهز ({lang}) - سيُرسل على {len(chunks)} أجزاء:")
            for idx, chunk in enumerate(chunks, 1):
                send_message(sender_id, f"الجزء {idx}/{len(chunks)}:\n\n{chunk}")
        send_message(sender_id, "🔁 أرسل طلباً جديداً في أي وقت!")
    else:
        send_message(sender_id, f"❌ حدث خطأ: {result['error']}\nحاول مرة ثانية.")

# ===== Webhook Verification =====
@app.route("/webhook", methods=["GET"])
def verify():
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")
    if token == VERIFY_TOKEN:
        return challenge, 200
    return "Forbidden", 403

# ===== استقبال الرسائل =====
@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json()
    if data.get("object") != "page":
        return "OK", 200

    for entry in data.get("entry", []):
        for event in entry.get("messaging", []):
            sender_id = event["sender"]["id"]

            # رسالة نصية
            if "message" in event:
                msg = event["message"]
                text = msg.get("text", "").strip()

                # Quick Reply (اختيار لغة)
                if msg.get("quick_reply"):
                    payload = msg["quick_reply"]["payload"]
                    if payload.startswith("LANG_"):
                        lang = payload[5:]
                        if sender_id in nadarUserData:
                            user_text = nadarUserData[sender_id]["text"]
                            del nadarUserData[sender_id]
                            t = threading.Thread(target=process_code_request, args=(sender_id, user_text, lang))
                            t.start()
                        else:
                            send_message(sender_id, "أرسل طلبك أولاً ثم اختر اللغة.")
                    return "OK", 200

                # أوامر نصية
                if text.lower() in ["start", "مرحبا", "هلا", "ابدأ", "hi", "hello"]:
                    send_main_menu(sender_id)
                else:
                    # حفظ الطلب وعرض اختيار اللغة
                    nadarUserData[sender_id] = {"text": text}
                    send_language_buttons(sender_id)

            # Postback (أزرار)
            elif "postback" in event:
                payload = event["postback"]["payload"]
                if payload == "DREAM":
                    send_message(sender_id, "✍️ أرسل وصف الكود اللي تريده...")
                elif payload == "HELP":
                    send_message(
                        sender_id,
                        "📖 التعليمات:\n"
                        "1. اضغط صنع الأحلام أو أرسل وصف الكود مباشرة\n"
                        "2. اختر لغة البرمجة\n"
                        "3. انتظر والكود يصلك جاهز\n"
                        "4. عدّل الخانات اللي تحتاجها حسب مشروعك"
                    )
                elif payload == "DEV":
                    send_message(sender_id, "👤 مطور النظام: @nnnnnnnnnr\n🔒 NaDaR System - حقوق محفوظة 2025")
                elif payload == "GET_STARTED":
                    send_main_menu(sender_id)

    return "OK", 200

# ===== الصفحة الرئيسية =====
@app.route("/")
def index():
    return "<h2>NaDaR System Bot - يعمل ✅</h2>"

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
