# config.py
# Bu yerga o'z ma'lumotlaringizni kiriting

import os

# @BotFather dan olingan bot tokeni
# Render'da: Environment -> Add Environment Variable -> BOT_TOKEN = sizning tokeningiz
# Lokal kompyuterda ishlatish uchun fallback sifatida eski token qoldirildi
BOT_TOKEN = os.environ.get("BOT_TOKEN", "8909251214:AAFWyG0wXZC7e5Zdqgg_WDkH9X2B2yfXmQA")

# Admin(lar)ning Telegram ID raqami(lari)
# ID ni bilish uchun @userinfobot ga /start bosing
ADMIN_IDS = [6280582915]

# Ma'lumotlar bazasi fayli nomi (o'zgartirish shart emas)
DB_NAME = "bot_database.db"

# Har bir sahifada nechta multfilm ko'rsatilishi (ro'yxatda)
PAGE_SIZE = 8
