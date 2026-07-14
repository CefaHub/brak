import asyncio
import os

from aiogram import Bot, Dispatcher, F
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (
    CallbackQuery,
    FSInputFile,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)
from PIL import Image, ImageDraw, ImageFont

BOT_TOKEN = "8274744803:AAGErvM-c0cPChmf6onJ8Ve1_zyN_5cRQjQ"

TEMPLATE_PATH = "brakhellokitty.png"
OUTPUT_PATH = "output.jpg"

TEXT_X = 300
TEXT_Y = 400
FONT_SIZE = 60
TEXT_COLOR = "black"


class MarriageState(StatesGroup):
    waiting_for_name = State()


def create_image(template_path: str, output_path: str, text: str, x: int, y: int) -> None:
    image = Image.open(template_path).convert("RGB")
    draw = ImageDraw.Draw(image)

    try:
        font = ImageFont.truetype("arial.ttf", FONT_SIZE)
    except Exception:
        font = ImageFont.load_default()

    draw.text((x, y), text, fill=TEXT_COLOR, font=font)
    image.save(output_path, "JPEG")


bot = Bot(BOT_TOKEN, default_parse_mode=ParseMode.HTML)
dp = Dispatcher(storage=MemoryStorage())


@dp.message(CommandStart())
async def start_command(message: Message, state: FSMContext):
    await state.clear()

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="💍 Заключить брак",
                    callback_data="marry",
                )
            ]
        ]
    )

    await message.answer(
        "Добро пожаловать!",
        reply_markup=keyboard,
    )


@dp.callback_query(F.data == "marry")
async def marry_callback(callback: CallbackQuery, state: FSMContext):
    if not os.path.exists(TEMPLATE_PATH):
        await callback.answer()
        await callback.message.answer("Файл шаблона не найден.")
        return

    await state.set_state(MarriageState.waiting_for_name)

    await callback.message.answer_photo(
        FSInputFile(TEMPLATE_PATH),
        caption="Заявление на регистрацию брака.\n\nНапишите имя супруга:",
    )

    await callback.answer()


@dp.message(MarriageState.waiting_for_name)
async def process_name(message: Message, state: FSMContext):
    spouse_name = (message.text or "").strip()

    if not spouse_name:
        await message.answer("Имя не может быть пустым. Введите имя снова.")
        return

    try:
        create_image(
            TEMPLATE_PATH,
            OUTPUT_PATH,
            spouse_name,
            TEXT_X,
            TEXT_Y,
        )
    except FileNotFoundError:
        await message.answer("Не удалось открыть шаблон изображения.")
        await state.clear()
        return
    except Exception as error:
        await message.answer(f"Ошибка при обработке изображения:\n{error}")
        await state.clear()
        return

    try:
        await message.answer_photo(
            FSInputFile(OUTPUT_PATH),
            caption="🎉 Поздравляем! Ваше свидетельство готово.",
        )
    finally:
        if os.path.exists(OUTPUT_PATH):
            try:
                os.remove(OUTPUT_PATH)
            except Exception:
                pass

    await state.clear()


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())    
