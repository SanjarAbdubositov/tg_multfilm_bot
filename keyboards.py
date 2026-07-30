# keyboards.py
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from config import PAGE_SIZE


def subscribe_keyboard(channels):
    """channels: list of (id, chat_id, title, invite_link)"""
    builder = InlineKeyboardBuilder()
    for ch_id, chat_id, title, invite_link in channels:
        link = invite_link or f"https://t.me/{str(chat_id).lstrip('@')}"
        builder.row(InlineKeyboardButton(text=f"📢 {title}", url=link))
    builder.row(InlineKeyboardButton(text="✅ Obuna bo'ldim", callback_data="check_sub"))
    return builder.as_markup()


def main_menu_keyboard():
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="📋 Multfilmlar ro'yxati", callback_data="list:0"))
    builder.row(InlineKeyboardButton(text="🎭 Janrlar bo'yicha", callback_data="genres"))
    return builder.as_markup()


def cartoons_list_keyboard(cartoons, page: int, total: int, genre: str = None):
    """cartoons: list of (id, code, title) - shu sahifadagilar"""
    builder = InlineKeyboardBuilder()
    for db_id, code, title in cartoons:
        builder.row(InlineKeyboardButton(text=title, callback_data=f"get:{code}"))

    nav_row = []
    prefix = f"genrelist:{genre}" if genre else "list"
    if page > 0:
        nav_row.append(InlineKeyboardButton(text="⬅️ Oldingi", callback_data=f"{prefix}:{page-1}"))
    if (page + 1) * PAGE_SIZE < total:
        nav_row.append(InlineKeyboardButton(text="Keyingi ➡️", callback_data=f"{prefix}:{page+1}"))
    if nav_row:
        builder.row(*nav_row)

    builder.row(InlineKeyboardButton(text="🏠 Bosh menyu", callback_data="home"))
    return builder.as_markup()


def genres_keyboard(genres):
    builder = InlineKeyboardBuilder()
    for g in genres:
        builder.row(InlineKeyboardButton(text=g, callback_data=f"genrelist:{g}:0"))
    builder.row(InlineKeyboardButton(text="🏠 Bosh menyu", callback_data="home"))
    return builder.as_markup()


def admin_menu_keyboard():
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="➕ Multfilm qo'shish", callback_data="admin:add_cartoon"))
    builder.row(InlineKeyboardButton(text="🗑 Multfilm o'chirish", callback_data="admin:del_cartoon"))
    builder.row(InlineKeyboardButton(text="📢 Kanal qo'shish", callback_data="admin:add_channel"))
    builder.row(InlineKeyboardButton(text="🗑 Kanal o'chirish", callback_data="admin:del_channel"))
    builder.row(InlineKeyboardButton(text="📣 Xabar yuborish (broadcast)", callback_data="admin:broadcast"))
    return builder.as_markup()


def cancel_keyboard():
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="❌ Bekor qilish", callback_data="admin:cancel"))
    return builder.as_markup()


def skip_keyboard():
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="⏭ O'tkazib yuborish", callback_data="admin:skip"))
    builder.row(InlineKeyboardButton(text="❌ Bekor qilish", callback_data="admin:cancel"))
    return builder.as_markup()
