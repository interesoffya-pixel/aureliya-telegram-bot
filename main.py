import os
import requests
import telebot
from collections import defaultdict

# НАСТРОЙКИ
BOT_TOKEN = os.getenv("BOT_TOKEN")
CF_TOKEN = os.getenv("CLOUDFLARE_API_TOKEN")
CF_ACCOUNT = os.getenv("CLOUDFLARE_ACCOUNT_ID")

if not BOT_TOKEN:
    raise ValueError("Не найден BOT_TOKEN")

if not CF_TOKEN or not CF_ACCOUNT:
    raise ValueError("Не настроен Cloudflare")

bot = telebot.TeleBot(BOT_TOKEN)

# Память диалогов
history = defaultdict(list)

MODEL = "@cf/meta/llama-3.1-8b-instruct"

# СИСТЕМНАЯ ИНСТРУКЦИЯ
SYSTEM_PROMPT = """
Ты Аурелия — интеллектуальный AI-ассистент проекта AURELIYA AI.
Общайся на русском языке.
Будь дружелюбной, умной и внимательной.
Помогай пользователям, объясняй технологии,
программирование и искусственный интеллект.
Не выдумывай факты.
"""


# ИСКУССТВЕННЫЙ ИНТЕЛЛЕКТ CLOUDFLARE
def ask_ai(chat_id, question):

    url = (
        f"https://api.cloudflare.com/client/v4/accounts/"
        f"{CF_ACCOUNT}/ai/run/{MODEL}"
    )

    history[chat_id].append(
        {"role": "user", "content": question}
    )

    history[chat_id] = history[chat_id][-12:]

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ] + history[chat_id]

    try:
        response = requests.post(
            url,
            headers={
                "Authorization": f"Bearer {CF_TOKEN}",
                "Content-Type": "application/json"
            },
            json={
                "messages": messages,
                "max_tokens": 800
            },
            timeout=60
        )

        response.raise_for_status()

        data = response.json()

        if not data.get("success"):
            raise RuntimeError(str(data.get("errors")))

        answer = data["result"]["response"]

        history[chat_id].append(
            {"role": "assistant", "content": answer}
        )

        return answer

    except Exception as e:
        print("Cloudflare error:", e)
        return "Сейчас у меня возникла техническая ошибка. Попробуй ещё раз ❤️"


# ПОИСК ФОТОГРАФИЙ
def search_photos(query):

    url = "https://commons.wikimedia.org/w/api.php"

    params = {
        "action": "query",
        "generator": "search",
        "gsrsearch": query,
        "gsrnamespace": 6,
        "gsrlimit": 5,
        "prop": "imageinfo",
        "iiprop": "url",
        "iiurlwidth": 1200,
        "format": "json"
    }

    response = requests.get(
        url,
        params=params,
        headers={"User-Agent": "AURELIYA-AI/1.0"},
        timeout=30
    )

    response.raise_for_status()

    pages = response.json().get(
        "query", {}
    ).get("pages", {})

    photos = []

    for page in pages.values():

        info = page.get("imageinfo", [])

        if info:
            photo = info[0].get("thumburl") or info[0].get("url")

            if photo:
                photos.append(photo)

    return photos


# КОМАНДА START
@bot.message_handler(commands=["start"])
def start(message):

    bot.send_message(
        message.chat.id,
        "Привет! ❤️ Я Аурелия!\n\n"
        "Теперь я подключаюсь к искусственному интеллекту.\n\n"
        "Можешь общаться со мной или искать фотографии.\n\n"
        "Команда поиска: /photo запрос"
    )


# ПОМОЩЬ
@bot.message_handler(commands=["help"])
def help_command(message):

    bot.send_message(
        message.chat.id,
        "Я Аурелия ❤️\n\n"
        "Просто напиши мне сообщение.\n"
        "/photo котики — поиск фотографий\n"
        "/clear — очистить историю диалога"
    )


# ОЧИСТКА ПАМЯТИ
@bot.message_handler(commands=["clear"])
def clear_history(message):

    history[message.chat.id] = []

    bot.send_message(
        message.chat.id,
        "История нашего разговора очищена ❤️"
    )


# ПОИСК ФОТО
@bot.message_handler(commands=["photo"])
def photo_command(message):

    query = message.text.replace("/photo", "", 1).strip()

    if not query:
        bot.send_message(
            message.chat.id,
            "Напиши, какие фотографии найти ❤️"
        )
        return

    bot.send_message(
        message.chat.id,
        "Ищу фотографии: " + query
    )

    try:
        photos = search_photos(query)

        if not photos:
            bot.send_message(
                message.chat.id,
                "К сожалению, фотографии не найдены."
            )
            return

        for photo in photos:
            bot.send_photo(message.chat.id, photo)

    except Exception as e:
        print("Photo error:", e)

        bot.send_message(
            message.chat.id,
            "Не удалось выполнить поиск фотографий."
        )


# ОБЩЕНИЕ С AI
@bot.message_handler(content_types=["text"])
def reply(message):

    if message.text.startswith("/"):
        return

    bot.send_chat_action(
        message.chat.id,
        "typing"
    )

    answer = ask_ai(
        message.chat.id,
        message.text
    )

    bot.send_message(
        message.chat.id,
        answer
    )


print("AURELIYA AI запущена!")

bot.infinity_polling(
    skip_pending=True,
    timeout=30,
    long_polling_timeout=30
)
