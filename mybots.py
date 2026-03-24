import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.types import InputMediaPhoto, InputMediaVideo
from aiogram.contrib.fsm_storage.memory import MemoryStorage
from aiogram.dispatcher.filters.state import State, StatesGroup
from aiogram.dispatcher import FSMContext
from aiogram.utils import executor

API_TOKEN = "8210908508:AAFYO32-WjsErLxZ5kP8shAiuaklmcXRZVY"

ADMIN_ID = [5875465209, 756199135]

GROUP_USERNAMES = [
    '@Yuk_markazi_yuk_yukla',
    '@yuk_markazi_yuk_uz',
    '@jizzaxyukmarkazi25',
    '@Yuk_markazi_Yuk_bor',
    '@uz_yuklar'
]

# 📊 STATISTIKA
stats = {
    "total_sent": 0,
    "groups": {}
}

bot = Bot(token=API_TOKEN, parse_mode="HTML")
storage = MemoryStorage()
dp = Dispatcher(bot, storage=storage)


# 🔹 STATES
class PostStates(StatesGroup):
    waiting_text = State()
    waiting_media = State()


# 🔹 START
@dp.message_handler(commands=['start'], user_id=ADMIN_ID)
async def start_handler(message: types.Message):
    await message.answer("Admin panelga xush kelibsiz!\n/post yozib post boshlang.")


# 🔹 POST BOSHLASH
@dp.message_handler(commands=['post'], user_id=ADMIN_ID)
async def post_start(message: types.Message):
    await message.answer("Post matnini yuboring (HTML link bilan yozishingiz mumkin):")
    await PostStates.waiting_text.set()


# 🔹 TEXT QABUL QILISH
@dp.message_handler(state=PostStates.waiting_text,
                    content_types=types.ContentType.TEXT,
                    user_id=ADMIN_ID)
async def get_text(message: types.Message, state: FSMContext):
    await state.update_data(post_text=message.text, media=[])
    await message.answer("Media (rasm/video) yuboring yoki /done bosing.")
    await PostStates.waiting_media.set()


# 🔹 MEDIA QABUL QILISH
@dp.message_handler(state=PostStates.waiting_media,
                    content_types=[types.ContentType.PHOTO, types.ContentType.VIDEO],
                    user_id=ADMIN_ID)
async def get_media(message: types.Message, state: FSMContext):
    data = await state.get_data()
    media = data.get("media", [])

    if message.photo:
        media.append(InputMediaPhoto(media=message.photo[-1].file_id))
    elif message.video:
        media.append(InputMediaVideo(media=message.video.file_id))

    await state.update_data(media=media)
    await message.answer("Qabul qilindi. Yana yuboring yoki /done bosing.")


# 🔹 POST YAKUNLASH
@dp.message_handler(commands=['done'], state=PostStates.waiting_media, user_id=ADMIN_ID)
async def finish_post(message: types.Message, state: FSMContext):
    data = await state.get_data()
    post_text = data.get("post_text")  # ❗ o‘zgartirmaymiz
    media = data.get("media", [])

    await state.finish()
    await message.answer("Post saqlandi. Yuborish boshlandi.")

    asyncio.create_task(send_posts(post_text, media))


# 🔹 STATISTIKA
@dp.message_handler(commands=['stats'], user_id=ADMIN_ID)
async def show_stats(message: types.Message):
    text = f"📊 <b>Statistika</b>\n\n"
    text += f"Jami yuborilgan: {stats['total_sent']}\n\n"

    for group, count in stats["groups"].items():
        text += f"{group}: {count} ta\n"

    await message.answer(text)


# 🔹 POST YUBORISH (HAR 30 MINUT)
async def send_posts(post_text, media):
    while True:
        for group in GROUP_USERNAMES:
            try:
                if media:
                    media_copy = media.copy()

                    # caption faqat birinchi media ga
                    if isinstance(media_copy[0], InputMediaPhoto):
                        media_copy[0] = InputMediaPhoto(
                            media=media_copy[0].media,
                            caption=post_text
                        )
                    elif isinstance(media_copy[0], InputMediaVideo):
                        media_copy[0] = InputMediaVideo(
                            media=media_copy[0].media,
                            caption=post_text
                        )

                    await bot.send_media_group(group, media_copy)
                else:
                    await bot.send_message(group, post_text)

                # 📊 STAT UPDATE
                stats["total_sent"] += 1
                stats["groups"][group] = stats["groups"].get(group, 0) + 1

            except Exception as e:
                print(f"Xatolik ({group}): {e}")

        await asyncio.sleep(900)  # 15 minut


# 🔹 IGNORE HAMMA
@dp.message_handler()
async def ignore_all(message: types.Message):
    pass


if __name__ == "__main__":
    executor.start_polling(dp, skip_updates=True)