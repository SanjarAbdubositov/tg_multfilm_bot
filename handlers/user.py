# handlers/user.py
from aiogram import Router, F, Bot
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery, InputMediaPhoto
from aiogram.exceptions import TelegramBadRequest

import database as db
from keyboards import (
    subscribe_keyboard, main_menu_keyboard, cartoons_list_keyboard,
    genres_keyboard
)
from config import PAGE_SIZE

router = Router()


async def check_subscription(bot: Bot, user_id: int, channels) -> bool:
    """Foydalanuvchi barcha talab qilingan kanallarga obuna bo'lganmi tekshiradi"""
    if not channels:
        return True
    for ch_id, chat_id, title, invite_link in channels:
        try:
            member = await bot.get_chat_member(chat_id=chat_id, user_id=user_id)
            if member.status in ("left", "kicked"):
                return False
        except TelegramBadRequest:
            # Bot kanalda admin emas yoki chat_id noto'g'ri - xatolikni log qilib o'tkazib yuboramiz
            return False
    return True


async def show_main_menu(message_or_cb, edit: bool = False):
    text = "🎬 Bosh menyu\n\nQuyidagilardan birini tanlang, yoki multfilm kodini yuboring:"
    if edit:
        await message_or_cb.message.edit_text(text, reply_markup=main_menu_keyboard())
    else:
        await message_or_cb.answer(text, reply_markup=main_menu_keyboard())


@router.message(CommandStart())
async def cmd_start(message: Message, bot: Bot):
    await db.add_user(message.from_user.id, message.from_user.username or "")

    channels = await db.get_all_channels()
    if not await check_subscription(bot, message.from_user.id, channels):
        await message.answer(
            "👋 Botdan foydalanish uchun avval quyidagi kanal(lar)ga obuna bo'ling, "
            "so'ng \"✅ Obuna bo'ldim\" tugmasini bosing:",
            reply_markup=subscribe_keyboard(channels)
        )
        return

    await show_main_menu(message)


@router.callback_query(F.data == "check_sub")
async def cb_check_sub(callback: CallbackQuery, bot: Bot):
    channels = await db.get_all_channels()
    if not await check_subscription(bot, callback.from_user.id, channels):
        await callback.answer("❗️ Siz hali barcha kanallarga obuna bo'lmadingiz!", show_alert=True)
        return
    await callback.message.delete()
    await show_main_menu(callback.message)
    await callback.answer()


@router.callback_query(F.data == "home")
async def cb_home(callback: CallbackQuery):
    await show_main_menu(callback, edit=True)
    await callback.answer()


# ---------- Ro'yxat ko'rsatish ----------

async def render_list(callback: CallbackQuery, page: int, genre: str = None):
    all_cartoons = await db.get_all_cartoons(genre)
    total = len(all_cartoons)
    start = page * PAGE_SIZE
    page_items = all_cartoons[start:start + PAGE_SIZE]

    if not page_items:
        await callback.answer("Hozircha bu bo'limda multfilm yo'q 😔", show_alert=True)
        return

    title = f"🎭 {genre}" if genre else "📋 Multfilmlar ro'yxati"
    text = f"{title}\n\nKerakli multfilmni tanlang:"
    await callback.message.edit_text(
        text,
        reply_markup=cartoons_list_keyboard(page_items, page, total, genre)
    )


@router.callback_query(F.data.startswith("list:"))
async def cb_list(callback: CallbackQuery):
    page = int(callback.data.split(":")[1])
    await render_list(callback, page)
    await callback.answer()


@router.callback_query(F.data == "genres")
async def cb_genres(callback: CallbackQuery):
    genres = await db.get_all_genres()
    if not genres:
        await callback.answer("Hozircha janrlar qo'shilmagan", show_alert=True)
        return
    await callback.message.edit_text("🎭 Janrni tanlang:", reply_markup=genres_keyboard(genres))
    await callback.answer()


@router.callback_query(F.data.startswith("genrelist:"))
async def cb_genre_list(callback: CallbackQuery):
    _, genre, page = callback.data.split(":")
    await render_list(callback, int(page), genre)
    await callback.answer()


# ---------- Multfilmni yuborish ----------

async def send_cartoon(chat_id, code, bot: Bot, message_to_reply: Message = None):
    cartoon = await db.get_cartoon_by_code(code)
    if not cartoon:
        text = "❌ Bunday kodli multfilm topilmadi. Kodni tekshirib qayta yuboring."
        if message_to_reply:
            await message_to_reply.answer(text)
        else:
            await bot.send_message(chat_id, text)
        return

    _id, code, title, description, genre, poster_file_id, video_file_id = cartoon
    caption = f"🎬 <b>{title}</b>\n\n{description or ''}"

    if poster_file_id:
        await bot.send_photo(chat_id, poster_file_id, caption=caption)
    else:
        await bot.send_message(chat_id, caption)

    await bot.send_video(chat_id, video_file_id, caption=f"🎬 {title}")


@router.callback_query(F.data.startswith("get:"))
async def cb_get_cartoon(callback: CallbackQuery, bot: Bot):
    code = callback.data.split(":", 1)[1]
    await callback.answer("Yuklanmoqda... ⏳")
    await send_cartoon(callback.from_user.id, code, bot)


# ---------- Matn orqali kod yuborilsa ----------

@router.message(F.text & ~F.text.startswith("/"))
async def handle_code_text(message: Message, bot: Bot):
    channels = await db.get_all_channels()
    if not await check_subscription(bot, message.from_user.id, channels):
        await message.answer(
            "❗️ Botdan foydalanish uchun avval kanal(lar)ga obuna bo'ling:",
            reply_markup=subscribe_keyboard(channels)
        )
        return

    code = message.text.strip()
    await send_cartoon(message.chat.id, code, bot, message_to_reply=message)
