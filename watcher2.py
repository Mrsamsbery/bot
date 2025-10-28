from telethon.sync import TelegramClient
from telethon.tl.types import (
    UserStatusOnline,
    UserStatusOffline,
    UserStatusRecently,
    UserStatusLastWeek,
    UserStatusLastMonth
)
import asyncio
import requests

# --- ДАННЫЕ ТВОЕГО АККАУНТА ---
api_id = 26577078
api_hash = "96b7950f29e5cad74ac7d00980360b7e"
phone = "+380956628812"   # твой номер Telegram

# --- СПИСОК ПОЛЬЗОВАТЕЛЕЙ И ИХ ЭМОДЗИ ---
users = {
    "kurilenko_yana": {"online": "🟢", "offline": "🔴", "hidden": "⚫️"},
    "Aleksandr19l": {"online": "🟣", "offline": "🟠", "hidden": "⚫️"}
}

# --- ДАННЫЕ БОТА ---
BOT_TOKEN = "8332365979:AAEdyl6ExeZ0VtCYvU1rqmwVeJjpHGIKKvM"
CHAT_ID = 373873346

# --- Функция отправки уведомлений в Telegram ---
def send_telegram(message):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    data = {"chat_id": CHAT_ID, "text": message}
    try:
        requests.post(url, data=data)
    except Exception as e:
        print(f"Ошибка отправки уведомления: {e}")

# --- Основной код ---
last_status_dict = {username: None for username in users.keys()}

async def monitor_user(client, target_username):
    global last_status_dict
    emojis = users[target_username]

    while True:
        try:
            user = await client.get_entity(target_username)
            status = user.status
            print(f"DEBUG: {target_username} status = {status}")

            last_status = last_status_dict[target_username]

            if isinstance(status, UserStatusOnline):
                if last_status != "online":
                    msg = f"{emojis['online']} @{target_username} сейчас онлайн!"
                    print(msg)
                    send_telegram(msg)
                    last_status_dict[target_username] = "online"

            elif isinstance(status, UserStatusOffline):
                if last_status != "offline":
                    msg = f"{emojis['offline']} @{target_username} ушёл из сети."
                    print(msg)
                    send_telegram(msg)
                    last_status_dict[target_username] = "offline"

            else:
                if last_status != "hidden":
                    msg = f"{emojis['hidden']} Статус @{target_username} скрыт или неизвестен."
                    print(msg)
                    send_telegram(msg)
                    last_status_dict[target_username] = "hidden"

            await asyncio.sleep(10)

        except Exception as e:
            print(f"❗️Ошибка для @{target_username}: {e}")
            await asyncio.sleep(15)

async def main():
    async with TelegramClient("session_new", api_id, api_hash) as client:
        await client.start(phone=phone)
        print(f"🔍 Начинаем отслеживать: {', '.join(users.keys())}")

        # Запускаем отдельные таски для каждого пользователя
        tasks = [monitor_user(client, username) for username in users.keys()]
        await asyncio.gather(*tasks)

asyncio.run(main())