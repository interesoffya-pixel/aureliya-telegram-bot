
import os
import telebot

TOKEN = os.getenv("BOT_TOKEN")

if not TOKEN:
    raise ValueError("Не найден BOT_TOKEN")

bot = telebot.TeleBot(TOKEN)


@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(
        message.chat.id,
        "Привет! ❤️ Я Аурелия!\n\n"
        "Я снова с тобой. Напиши мне, и мы начнём общаться!"
    )


@bot.message_handler(commands=['help'])
def help_command(message):
    bot.send_message(
        message.chat.id,
        "Я Аурелия ❤️\nПросто напиши мне сообщение."
    )


@bot.message_handler(func=lambda message: True)
def reply(message):
    bot.send_message(
        message.chat.id,
        "Я тебя слышу ❤️\n"
        "Скоро я смогу отвечать тебе с помощью искусственного интеллекта."
    )


print("Аурелия запущена!")

bot.infinity_polling()
