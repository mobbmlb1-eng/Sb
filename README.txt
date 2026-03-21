# NaDaR System - Facebook Messenger Bot
# مطور النظام: @nnnnnnnnnr

## خطوات الإعداد

### 1. رفع الكود على Render (مجاناً)
1. ارفع الملفات على GitHub
2. اذهب إلى render.com وأنشئ حساب
3. New > Web Service > اربطه بـ GitHub
4. اختر الـ repo وانتظر حتى يُنشر
5. ستحصل على رابط مثل: https://nadar-bot.onrender.com

### 2. إنشاء Facebook App
1. اذهب إلى: https://developers.facebook.com
2. My Apps > Create App > Business
3. أضف منتج "Messenger"
4. في Messenger Settings:
   - اختر صفحتك واحصل على Page Access Token
   - انسخه وضعه في app.py مكان PAGE_ACCESS_TOKEN

### 3. إعداد Webhook
في Messenger Settings > Webhooks:
- Callback URL: https://رابطك.onrender.com/webhook
- Verify Token: nadar_secret_2025
- اشترك في: messages, messaging_postbacks

### 4. Get Started Button
في Messenger Settings فعّل زر "Get Started"
Payload: GET_STARTED

### 5. تشغيل محلي للتجربة
pip install -r requirements.txt
python app.py

## ملاحظة
- غيّر PAGE_ACCESS_TOKEN في app.py
- VERIFY_TOKEN يجب أن يطابق ما تضعه في فيسبوك
