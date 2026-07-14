import asyncio
import os
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, CallbackQuery, FSInputFile
from aiogram.utils.keyboard import InlineKeyboardBuilder
from PIL import Image, ImageDraw, ImageFont

# ========== КОНФИГ ==========
BOT_TOKEN = "8274744803:AAGErvM-c0cPChmf6onJ8Ve1_zyN_5cRQjQ"

# Путь к шаблону
TEMPLATE_PATH = "brakhellokitty.png"

# Координаты для вставки имени (подберите под свой шаблон)
TEXT_X = 300  # по горизонтали (пиксели)
TEXT_Y = 400  # по вертикали
FONT_SIZE = 60
FONT_COLOR = (0, 0, 0)  # чёрный, можно (255,255,255) для белого
# =============================

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


# ---------- FSM (состояния) ----------
class MarriageForm(StatesGroup):
    waiting_for_spouse_name = State()


# ---------- ХЕЛПЕР: наложение текста ----------
def add_text_to_image(image_path, text, x, y, font_size=60, color=(0, 0, 0)):
    """Открывает изображение, рисует текст в координатах (x,y) и сохраняет как output.jpg"""
    img = Image.open(image_path)
    draw = ImageDraw.Draw(img)

    # Попробуем загрузить шрифт (если нет, используем дефолтный)
    try:
        font = ImageFont.truetype("arial.ttf", font_size)
    except:
        font = ImageFont.load_default()

    draw.text((x, y), text, fill=color, font=font)

    output_path = "output.jpg"
    img.save(output_path)
    return output_path


# ---------- МЕНЮ (старт) ----------
@dp.message(Command("start"))
async def cmd_start(message: Message):
    builder = InlineKeyboardBuilder()
    builder.button(text="💍 Заключить брак", callback_data="marry")
    builder.button(text="📜 Мои браки (скоро)", callback_data="my_marriages")
    builder.adjust(1)
    await message.answer(
        "👰 Добро пожаловать в свадебный бот!\n"
        "Выберите действие:",
        reply_markup=builder.as_markup()
    )


# ---------- ОБРАБОТКА КНОПКИ "Заключить брак" ----------
@dp.callback_query(F.data == "marry")
async def cmd_marry(callback: CallbackQuery, state: FSMContext):
    # Отправляем фото с подписью
    photo = FSInputFile(TEMPLATE_PATH)
    await callback.message.answer_photo(
        photo,
        caption="📄 *Заявление на регистрацию брака*\n\nНапишите имя супруга:",
        parse_mode="Markdown"
    )
    # Переходим в состояние ожидания имени
    await state.set_state(MarriageForm.waiting_for_spouse_name)
    await callback.answer()  # убираем "часики" на кнопке


# ---------- ПОЛУЧЕНИЕ ИМЕНИ ----------
@dp.message(StateFilter(MarriageForm.waiting_for_spouse_name))
async def get_spouse_name(message: Message, state: FSMContext):
    name = message.text.strip()
    if not name:
        await message.answer("Пожалуйста, введите имя (не пустое).")
        return

    # Генерируем изображение с именем
    try:
        output_img = add_text_to_image(
            TEMPLATE_PATH,
            name,
            TEXT_X,
            TEXT_Y,
            FONT_SIZE,
            FONT_COLOR
        )
        # Отправляем готовое фото
        with open(output_img, "rb") as f:
            await message.answer_photo(
                f,
                caption=f"🎉 Поздравляем! Вы заключили брак с *{name}*! 💕",
                parse_mode="Markdown"
            )
        # Удаляем временный файл (опционально)
        os.remove(output_img)
    except Exception as e:
        await message.answer("❌ Произошла ошибка при создании фото. Попробуйте позже.")
        print(e)

    # Выходим из состояния
    await state.clear()


# ---------- ЗАПУСК ----------
async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())