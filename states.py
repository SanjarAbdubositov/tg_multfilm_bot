# states.py
from aiogram.fsm.state import State, StatesGroup


class AddCartoon(StatesGroup):
    waiting_title = State()
    waiting_code = State()
    waiting_description = State()
    waiting_genre = State()
    waiting_poster = State()
    waiting_video = State()


class DeleteCartoon(StatesGroup):
    waiting_code = State()


class AddChannel(StatesGroup):
    waiting_chat_id = State()
    waiting_title = State()
    waiting_link = State()


class Broadcast(StatesGroup):
    waiting_message = State()


class UserSearch(StatesGroup):
    waiting_code = State()
