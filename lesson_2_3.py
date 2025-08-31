from aiogram import Bot, Dispatcher, types, executor
from tokens import token_1
import logging, sqlite3, time
from aiogram.dispatcher.filters.state import State, StatesGroup
from aiogram.contrib.fsm_storage.memory import MemoryStorage
from aiogram.dispatcher.storage import FSMContext

bot = Bot(token=token_1)
storage = MemoryStorage()
dp = Dispatcher(bot, storage=storage)
logging.basicConfig(level=logging.INFO)

connect_1 = sqlite3.connect("data_bases/users.db")
cursor_1 = connect_1.cursor()

cursor_1.execute("""CREATE TABLE IF NOT EXISTS user(
                 id INTEGER PRIMARY KEY,
                 tg_id VARCHAR(255),
                 first_name VARCHAR(255),
                 last_name VARCHAR(255),
                 username VARCHAR(255),
                 created_at VARCHAR(255)
)""")
connect_1.commit()

connect_2 = sqlite3.connect("data_bases/applications.db")
cursor_2 = connect_2.cursor()

cursor_2.execute("""CREATE TABLE IF NOT EXISTS application(
               id INTEGER PRIMARY KEY,
               user_id VARCHAR(255),
               first_name VARCHAR(255),
               last_name VARCHAR(255),
               phone_number VARCHAR(255),
               direction VARCHAR(255),
               created_at VARCHAR(255)
)""")
connect_2.commit()

start_buttons = [
    types.KeyboardButton("О нас"),
    types.KeyboardButton("Адрес"),
    types.KeyboardButton("Курсы"),
    types.KeyboardButton("Подать заявку")
]
start_keybords = types.ReplyKeyboardMarkup(resize_keyboard=True).add(*start_buttons)

@dp.message_handler(commands='start')
async def start(message:types.Message):
    cursor_1.execute(f"""SELECT tg_id FROM user WHERE tg_id = {message.from_user.id}""")
    data = cursor_1.fetchall()

    if data == []:
        cursor_1.execute("""INSERT INTO user(tg_id, first_name, last_name, username, created_at) VALUES(?, ?, ?, ?, ?)""", (message.from_user.id, message.from_user.first_name, message.from_user.last_name, message.from_user.username, time.ctime()))
        connect_1.commit()

    await message.answer(f"Здраствуйте {message.from_user.full_name}", reply_markup=start_keybords)

@dp.message_handler(text="О нас")
async def about_us(message:types.Message):
    await message.reply("Мы It компания")

@dp.message_handler(text="Адрес")
async def adres(message:types.Message):
    await message.reply("Наш адрес: Ресторан кубаныч")
    await message.answer_location(40.70575420264287, 72.8798763215876)

class ApplicationState(StatesGroup):
    first_name = State()
    last_name = State()
    phone_number = State()
    direction = State()

@dp.message_handler(text="Подать заявку")
async def to_applicate(message:types.Message):
    await message.answer("Ваша имя?")
    await ApplicationState.first_name.set()

@dp.message_handler(state=ApplicationState.first_name)
async def get_last_name(message:types.Message, state:FSMContext):
    await state.update_data(first_name=message.text)
    await message.answer("Ваша фамилия?")
    await ApplicationState.next()

@dp.message_handler(state=ApplicationState.last_name)
async def get_phone_number(message:types.Message, state:FSMContext):
    await state.update_data(last_name=message.text)
    await message.answer("Номер телефона?")
    await ApplicationState.next()

@dp.message_handler(state=ApplicationState.phone_number)
async def get_direction(message:types.Message, state:FSMContext):
    await state.update_data(phone_number=message.text)
    await message.answer("Направление?")
    await ApplicationState.next()



@dp.message_handler(state=ApplicationState.direction)
async def the_last(message:types.Message, state:FSMContext):
    await state.update_data(direction=message.text)
    await ApplicationState.last()
    await message.answer("Ваши данные успешно сохранены.")
    result = await storage.get_data(user=message.from_user.id)
    send_message = f"""{time.ctime()}
Заявка на курсы
Имя: {result['first_name']}
Фамилия: {result['last_name']}
Номер телефона: {result['phone_number']}
Направление: {result['direction']}"""
    
    cursor_2.execute("""INSERT INTO application(user_id, first_name, last_name, phone_number, direction, created_at) VALUES(?, ?, ?, ?, ?, ?)""", (message.from_user.id, result['first_name'], result['last_name'], result['phone_number'], result['direction'], time.ctime()))
    connect_2.commit()

    await message.answer(send_message)

executor.start_polling(dp)
