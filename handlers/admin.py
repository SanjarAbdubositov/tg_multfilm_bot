# handlers/admin.py
import asyncio
from aiogram import Router, F, Bot
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.exceptions import TelegramForbiddenError, TelegramRetryAfter

import database as db
from config import ADMIN_IDS
from keyboards import admin_menu_keyboard, cancel_keyboard, skip_keyboard
from states import AddCartoon, DeleteCartoon, AddChannel, Broadcast

router = Router()


def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_IDS


@router.message(Command("admin"))
async def cmd_admin(message: Message):
    if not is_admin(message.from_user.id):
        return
    await message.answer("⚙️ Admin panel", reply_markup=admin_menu_keyboard())


@router.callback_query(F.data == "admin:cancel")
async def cb_cancel(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("⚙️ Admin panel", reply_markup=admin_menu_keyboard())
    await callback.answer("Bekor qilindi")


# ---------- Multfilm qo'shish ----------

@router.callback_query(F.data == "admin:add_cartoon")
async def cb_add_cartoon(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return
    await state.set_state(AddCartoon.waiting_title)
    await callback.message.edit_text(
        "🎬 Multfilm nomini yuboring:", reply_markup=cancel_keyboard()
    )
    await callback.answer()


@router.message(AddCartoon.waiting_title)
async def add_cartoon_title(message: Message, state: FSMContext):
    await state.update_data(title=message.text)
    await state.set_state(AddCartoon.waiting_code)
    await message.answer(
        "🔑 Endi shu multfilm uchun kod kiriting (masalan: zootopia, 001 va h.k.):",
        reply_markup=cancel_keyboard()
    )


@router.message(AddCartoon.waiting_code)
async def add_cartoon_code(message: Message, state: FSMContext):
    code = message.text.strip()
    existing = await db.get_cartoon_by_code(code)
    if existing:
        await message.answer(
            "⚠️ Bu kod band qilingan, boshqa kod kiriting:", reply_markup=cancel_keyboard()
        )
        return
    await state.update_data(code=code)
    await state.set_state(AddCartoon.waiting_description)
    await message.answer(
        "📝 Multfilm haqida qisqacha tavsif yuboring:", reply_markup=cancel_keyboard()
    )


@router.message(AddCartoon.waiting_description)
async def add_cartoon_description(message: Message, state: FSMContext):
    await state.update_data(description=message.text)
    await state.set_state(AddCartoon.waiting_genre)
    await message.answer(
        "🎭 Janrini yuboring (masalan: Multfilm, Anime, Serial):",
        reply_markup=cancel_keyboard()
    )


@router.message(AddCartoon.waiting_genre)
async def add_cartoon_genre(message: Message, state: FSMContext):
    await state.update_data(genre=message.text.strip())
    await state.set_state(AddCartoon.waiting_poster)
    await message.answer(
        "🖼 Poster (rasm) yuboring, yoki o'tkazib yuboring:",
        reply_markup=skip_keyboard()
    )


@router.message(AddCartoon.waiting_poster, F.photo)
async def add_cartoon_poster(message: Message, state: FSMContext):
    poster_file_id = message.photo[-1].file_id
    await state.update_data(poster_file_id=poster_file_id)
    await state.set_state(AddCartoon.waiting_video)
    await message.answer("🎥 Endi multfilm videosini yuboring:", reply_markup=cancel_keyboard())


@router.callback_query(F.data == "admin:skip", AddCartoon.waiting_poster)
async def add_cartoon_skip_poster(callback: CallbackQuery, state: FSMContext):
    await state.update_data(poster_file_id=None)
    await state.set_state(AddCartoon.waiting_video)
    await callback.message.edit_text("🎥 Endi multfilm videosini yuboring:")
    await callback.answer()


@router.message(AddCartoon.waiting_video, F.video)
async def add_cartoon_video(message: Message, state: FSMContext):
    video_file_id = message.video.file_id
    data = await state.get_data()

    await db.add_cartoon(
        code=data["code"],
        title=data["title"],
        description=data.get("description", ""),
        genre=data.get("genre", ""),
        poster_file_id=data.get("poster_file_id"),
        video_file_id=video_file_id
    )
    await state.clear()
    await message.answer(
        f"✅ Multfilm muvaffaqiyatli qo'shildi!\n\n"
        f"🎬 Nomi: {data['title']}\n"
        f"🔑 Kodi: {data['code']}",
        reply_markup=admin_menu_keyboard()
    )


# ---------- Multfilm o'chirish ----------

@router.callback_query(F.data == "admin:del_cartoon")
async def cb_del_cartoon(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return
    await state.set_state(DeleteCartoon.waiting_code)
    await callback.message.edit_text(
        "🗑 O'chirmoqchi bo'lgan multfilmning kodini yuboring:",
        reply_markup=cancel_keyboard()
    )
    await callback.answer()


@router.message(DeleteCartoon.waiting_code)
async def del_cartoon_code(message: Message, state: FSMContext):
    code = message.text.strip()
    success = await db.delete_cartoon_by_code(code)
    await state.clear()
    if success:
        await message.answer(f"✅ '{code}' kodli multfilm o'chirildi.", reply_markup=admin_menu_keyboard())
    else:
        await message.answer(f"❌ '{code}' kodli multfilm topilmadi.", reply_markup=admin_menu_keyboard())


# ---------- Kanal qo'shish ----------

@router.callback_query(F.data == "admin:add_channel")
async def cb_add_channel(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return
    await state.set_state(AddChannel.waiting_chat_id)
    await callback.message.edit_text(
        "📢 Kanal username yoki ID sini yuboring (masalan: @mychannel).\n\n"
        "⚠️ Diqqat: bot shu kanalda ADMIN bo'lishi shart, aks holda obunani tekshira olmaydi!",
        reply_markup=cancel_keyboard()
    )
    await callback.answer()


@router.message(AddChannel.waiting_chat_id)
async def add_channel_id(message: Message, state: FSMContext):
    await state.update_data(chat_id=message.text.strip())
    await state.set_state(AddChannel.waiting_title)
    await message.answer("📝 Kanal nomini yuboring (foydalanuvchiga ko'rinadigan nom):", reply_markup=cancel_keyboard())


@router.message(AddChannel.waiting_title)
async def add_channel_title(message: Message, state: FSMContext):
    await state.update_data(title=message.text.strip())
    await state.set_state(AddChannel.waiting_link)
    await message.answer(
        "🔗 Kanalga qo'shilish havolasini yuboring (masalan: https://t.me/mychannel):",
        reply_markup=cancel_keyboard()
    )


@router.message(AddChannel.waiting_link)
async def add_channel_link(message: Message, state: FSMContext):
    data = await state.get_data()
    await db.add_channel(data["chat_id"], data["title"], message.text.strip())
    await state.clear()
    await message.answer(f"✅ Kanal qo'shildi: {data['title']}", reply_markup=admin_menu_keyboard())


# ---------- Kanal o'chirish ----------

@router.callback_query(F.data == "admin:del_channel")
async def cb_del_channel(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return
    channels = await db.get_all_channels()
    if not channels:
        await callback.answer("Hozircha kanal qo'shilmagan", show_alert=True)
        return
    text = "🗑 O'chirish uchun kanal raqamini /delch buyrug'i bilan yuboring:\n\n"
    for ch_id, chat_id, title, link in channels:
        text += f"ID: {ch_id} — {title} ({chat_id})\n"
    text += "\nMasalan: /delch 1"
    await callback.message.edit_text(text, reply_markup=admin_menu_keyboard())
    await callback.answer()


@router.message(Command("delch"))
async def cmd_delch(message: Message):
    if not is_admin(message.from_user.id):
        return
    parts = message.text.split()
    if len(parts) != 2 or not parts[1].isdigit():
        await message.answer("To'g'ri format: /delch 1")
        return
    await db.remove_channel(int(parts[1]))
    await message.answer("✅ Kanal o'chirildi.", reply_markup=admin_menu_keyboard())


# ---------- Broadcast ----------

@router.callback_query(F.data == "admin:broadcast")
async def cb_broadcast(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return
    await state.set_state(Broadcast.waiting_message)
    await callback.message.edit_text(
        "📣 Barcha foydalanuvchilarga yuboriladigan xabarni yuboring "
        "(matn, rasm, video — nima yubormang, o'shani hammaga forward qilaman):",
        reply_markup=cancel_keyboard()
    )
    await callback.answer()


@router.message(Broadcast.waiting_message)
async def broadcast_send(message: Message, state: FSMContext, bot: Bot):
    await state.clear()
    user_ids = await db.get_all_user_ids()
    status_msg = await message.answer(f"📤 Yuborilmoqda... (0/{len(user_ids)})")

    sent, failed = 0, 0
    for i, uid in enumerate(user_ids, start=1):
        try:
            await message.copy_to(uid)
            sent += 1
        except TelegramRetryAfter as e:
            await asyncio.sleep(e.retry_after)
            try:
                await message.copy_to(uid)
                sent += 1
            except Exception:
                failed += 1
        except TelegramForbiddenError:
            failed += 1
        except Exception:
            failed += 1

        if i % 20 == 0:
            try:
                await status_msg.edit_text(f"📤 Yuborilmoqda... ({i}/{len(user_ids)})")
            except Exception:
                pass
        await asyncio.sleep(0.05)  # flood limitga tushmaslik uchun

    await status_msg.edit_text(
        f"✅ Xabar yuborildi!\n\n✅ Muvaffaqiyatli: {sent}\n❌ Yetib bormadi: {failed}"
    )
    await message.answer("⚙️ Admin panel", reply_markup=admin_menu_keyboard())
