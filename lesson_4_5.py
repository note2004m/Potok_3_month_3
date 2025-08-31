from aiogram import Bot, Dispatcher, types, executor
from aiogram.dispatcher.filters.state import State, StatesGroup
from aiogram.contrib.fsm_storage.memory import MemoryStorage
from aiogram.dispatcher.storage import FSMContext
import sqlite3, logging, time, random, asyncio
from tokens import bank_token

bot = Bot(token=bank_token)
storage = MemoryStorage()
dp = Dispatcher(bot, storage=storage)
logging.basicConfig(level=logging.INFO)

connect = sqlite3.connect("data_bases/bank.db")
cursor = connect.cursor()

cursor.execute("""CREATE TABLE IF NOT EXISTS user(
                 id INTEGER PRIMARY KEY,
                 tg_id VARCHAR(255),
                 full_name VARCHAR(255),
                 wallet_id VARCHAR(16),
                 balance INTEGER DEFAULT 0,
                 created_at VARCHAR(255)
)""")
connect.commit()

cursor.execute("""CREATE TABLE IF NOT EXISTS transfer(
               id INTEGER PRIMARY KEY,
               sender_fullname VARCHAR(255),
               sender_wallet_id VARCHAR(16),
               recipient_fullname VARCHAR(255),
               recipient_wallet_id VARCHAR(16),
               amount INTEGER,
               created_at VARCHAR(255)
)""")
connect.commit()

class RegistrationState(StatesGroup):
    full_name = State()
    balance = State()

@dp.message_handler(commands='start')
async def start(message:types.Message, state:FSMContext):
    cursor.execute(f"SELECT * FROM user WHERE tg_id = ?", (message.from_user.id,))
    result = cursor.fetchall()

    if result != []:
        await message.answer(f"""Здраствуйте {result[0][2]}!
Узнать свой лицевой счет и баланс: /balance
Сделать перевод другому человеку: /transfer""")
    else:
        async with state.proxy() as data:
            data["tg_id"] = message.from_user.id

        await message.answer("Здраствуйте, пожалуйста пройдите регистрацию.")
        await asyncio.sleep(0.7)
        await message.answer("Ваше полное имя?")
        await RegistrationState.full_name.set()

@dp.message_handler(state=RegistrationState.full_name)
async def get_wallet(message:types.Message, state:FSMContext):
    async with state.proxy() as data:
        data["full_name"] = message.text
        
    w_id = ''
    while True:
        for i in range(16):
            ran = random.randint(1, 9)
            w_id += str(ran)
        
        print(w_id)
        cursor.execute(f"SELECT wallet_id FROM user WHERE wallet_id = ?", (w_id,))
        result = cursor.fetchall()

        if result == []:
            break
    
    async with state.proxy() as data:
        data["wallet_id"] = w_id

    await message.answer(f"Ваш лицевой счет: {w_id}")
    await asyncio.sleep(0.7)
    await message.answer("Введите начальный баланс")
    await RegistrationState.next()

@dp.message_handler(state=RegistrationState.balance)
async def get_balance(message:types.Message, state:FSMContext):
    try:
        balance = int(message.text.strip())
    except ValueError:
        await message.answer("Пожалуйста введите число.")
        return
    
    async with state.proxy() as data:
        data["balance"] = balance
        data["created_at"] = time.ctime()
    
    await RegistrationState.last()

    try:
        cursor.execute("INSERT INTO user(tg_id, full_name, wallet_id, balance, created_at) VALUES(?, ?, ?, ?, ?)",
            (
            data["tg_id"],
            data["full_name"],
            data["wallet_id"],
            data["balance"],
            data["created_at"]
            )
        )
        connect.commit()
    except Exception as e:
        await message.answer(f"Ошибка при добавлении в базу данных: {e}")
    
    await state.finish()
    await message.answer("Поздравляем с успешной регистрацией!")
    await asyncio.sleep(0.7)
    await message.answer(f"""Здраствуйте!
Узнать свой лицевой счет и баланс: /balance
Сделать перевод другому человеку: /transfer""")
    
@dp.message_handler(commands='balance')
async def balance(message:types.Message):
    cursor.execute("SELECT * FROM user WHERE tg_id = ?", (message.from_user.id,))
    data = cursor.fetchall()

    await message.answer(f"Ваш лицевой счет: {data[0][3]}\nВаш баланс: {data[0][4]}")

class TransferState(StatesGroup):
    recipient_wallet_id = State()
    amount = State()

@dp.message_handler(commands='transfer')
async def transfer(message:types.Message, state:FSMContext):
    cursor.execute("SELECT * FROM user WHERE tg_id = ?", (message.from_user.id,))
    result = cursor.fetchall()

    async with state.proxy() as data:
        data["sender_fullname"] = result[0][2]
        data["sender_wallet_id"] = result[0][3]

    await message.answer("Введите лицевой счет вашего получателя:")
    await TransferState.recipient_wallet_id.set()

@dp.message_handler(state=TransferState.recipient_wallet_id)
async def get_recipient_wallet_id(message:types.Message, state:FSMContext):
    cursor.execute("SELECT * FROM user WHERE wallet_id = ?", (message.text,))
    result = cursor.fetchall()

    if result == []:
        await message.answer("Пользователя с таким лицевым счетом не существует!")
    else:
        async with state.proxy() as data:
            data["recipient_fullname"] = result[0][2]
            data["recipient_wallet_id"] = result[0][3]

        await message.answer("Введите сумму которую хотите перевести:")
        await TransferState.next()

@dp.message_handler(state=TransferState.amount)
async def amount(message:types.Message, state:FSMContext):
    cursor.execute("SELECT balance FROM user WHERE tg_id = ?", (message.from_user.id,))
    result = cursor.fetchall()

    if not message.text.isdigit():
        await message.answer("Пожалуйста, введите корректную сумму(целое чмсло).")
        return
    
    amount = int(message.text)

    if amount > result[0][0]:
        await message.answer("У вас не достаточна средств!")
    else:
        async with state.proxy() as data:
            data['amount'] = amount
            data['created_at'] = time.asctime()
        await TransferState.last()

        cursor.execute("INSERT INTO transfer(sender_fullname, sender_wallet_id, recipient_fullname, recipient_wallet_id, amount, created_at) VALUES(?, ?, ?, ?, ?, ?)",
            (
                data["sender_fullname"],
                data["sender_wallet_id"],
                data["recipient_fullname"],
                data["recipient_wallet_id"],
                data["amount"],
                data["created_at"]
            )
        )
        connect.commit()

        cursor.execute("UPDATE user SET balance = balance - ? WHERE wallet_id = ?", (data["amount"], data["sender_wallet_id"]))
        cursor.execute("UPDATE user SET balance = balance + ? WHERE wallet_id = ?", (data["amount"], data["recipient_wallet_id"]))
        connect.commit()

        cursor.execute("SELECT tg_id FROM user WHERE wallet_id = ?", (data["recipient_wallet_id"],))
        result = cursor.fetchall()

        await state.finish()
        await bot.send_message(result[0][0], f"Ваш баланс пополнен на {data['amount']} сом.")
        await message.answer("Вы успешно перевели деньги.")

executor.start_polling(dp)