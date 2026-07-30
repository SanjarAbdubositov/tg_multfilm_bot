# 🎬 Multfilm Telegram Bot

Kanalga majburiy obuna + kod orqali multfilm beruvchi Telegram bot.

## 📁 Fayl tuzilishi

```
tg_multfilm_bot/
├── main.py           ← botni ishga tushirish
├── config.py          ← token, admin ID'lar
├── database.py         ← SQLite bilan ishlash
├── keyboards.py         ← inline tugmalar
├── states.py           ← admin uchun FSM holatlari
└── handlers/
    ├── user.py         ← oddiy foydalanuvchi logikasi
    └── admin.py         ← admin panel logikasi
```

## ⚙️ O'rnatish

### 1. Python o'rnatilganini tekshiring (3.10+ tavsiya etiladi)

### 2. Kerakli kutubxonalarni o'rnating

```bash
pip install -r requirements.txt
```

### 3. Bot yarating

1. Telegramda [@BotFather](https://t.me/BotFather) ga o'ting
2. `/newbot` buyrug'ini yuboring, nom va username bering
3. Sizga beriladigan **tokenni** nusxalab oling

### 4. `config.py` faylini to'ldiring

```python
BOT_TOKEN = "1234567890:AAExxxxxxxxxxxxxxxxxxxxxxxx"  # BotFather bergan token
ADMIN_IDS = [123456789]  # sizning Telegram ID raqamingiz
```

Telegram ID raqamingizni bilish uchun [@userinfobot](https://t.me/userinfobot) ga `/start` bosing.

### 5. Botni ishga tushiring

```bash
python main.py
```

Terminalda `✅ Bot ishga tushdi...` yozuvi chiqsa — hammasi tayyor.

---

## 🔑 Bot qanday ishlaydi

### Oddiy foydalanuvchi uchun:
1. `/start` bosadi
2. Agar kerakli kanal(lar)ga obuna bo'lmagan bo'lsa — obuna bo'lish so'raladi
3. "✅ Obuna bo'ldim" tugmasini bosadi (bot qayta tekshiradi)
4. Bosh menyudan **"📋 Multfilmlar ro'yxati"** yoki **"🎭 Janrlar"** ni tanlaydi
5. Yoki to'g'ridan-to'g'ri **kodni** yozib yuboradi (masalan: `zootopia`)
6. Bot poster + tavsif + videoni yuboradi

### Admin uchun:
`/admin` buyrug'i orqali admin panel ochiladi:
- ➕ **Multfilm qo'shish** — nom, kod, tavsif, janr, poster, video ketma-ket so'raladi
- 🗑 **Multfilm o'chirish** — kod orqali
- 📢 **Kanal qo'shish** — obuna talab qilinadigan kanal qo'shish
- 🗑 **Kanal o'chirish**
- 📣 **Broadcast** — barcha foydalanuvchilarga xabar yuborish

---

## ⚠️ MUHIM: Kanal sozlash

Bot obunani tekshirishi uchun:
1. Botni kerakli kanalga **ADMIN** qilib qo'shing (kamida "obunachilarni ko'rish" huquqi bilan)
2. Keyin `/admin` orqali "Kanal qo'shish" bo'limida kanal `chat_id` sini kiriting:
   - Ochiq kanal bo'lsa: `@kanal_username` shaklida
   - Yopiq kanal bo'lsa: kanalning raqamli ID sini kiriting (masalan `-1001234567890`)

Bot administratori bo'lmagan kanalda obunani tekshira olmaydi!

---

## 🚀 Botni doimiy ishlashi uchun (server/VPS da)

Kompyuteringizni o'chirsangiz bot ham to'xtaydi. Doimiy ishlashi uchun:
- Arzon VPS (masalan Timeweb, Hetzner) ijaraga oling
- `screen` yoki `systemd` orqali botni fon rejimida ishga tushiring:

```bash
screen -S multfilmbot
python main.py
# Ctrl+A keyin D bosib screen'dan chiqing (bot ishlashda davom etadi)
```

---

## 🧩 Kelajakda qo'shish mumkin bo'lgan funksiyalar

- Referal tizimi (do'st taklif qilsa bonus)
- Premium foydalanuvchilar (reklamasiz)
- Video oldidan reklama ko'rsatish
- Ko'p tilli interfeys
