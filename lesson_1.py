from aiogram import Bot, Dispatcher, types, executor

bot = Bot(token="8021980896:AAE0G2Xt7SAH6SvXMaedx99Xdut4Sz13Z3E")
dp = Dispatcher(bot)

@dp.message_handler(commands='start')
async def start(message:types.Message):
    await message.answer("Добро пожаловать на наш бот!")
    await message.answer("/test")

@dp.message_handler(text="Как ты?")
async def how_r_u(message:types.Message):
    await message.reply("Хорошо")

@dp.message_handler(commands='test')
async def test(message:types.Message):
    # await message.answer(f"Здраствуте {message.from_user.full_name}")
    # await message.answer_contact("+996552878777", "Aybek", "Ibragimov")
    # await message.answer_location(40.70575420264287, 72.8798763215876)
    # await message.answer_dice(emoji="🎳")

    await message.answer_photo("https://s3.stroi-news.ru/img/krasivie-kartinki-peizazh-1.jpg")
    with open("music.mp3", "rb") as my_music:
        await message.answer_audio(my_music)
    with open("music.mp3", "rb") as my_music:
        await message.answer_voice(my_music)

@dp.message_handler()
async def not_found(message:types.Message):
    await message.reply("Я вас не понимаю. /start")

executor.start_polling(dp)