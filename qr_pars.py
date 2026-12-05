import asyncio
from parser import HASH_ID, API_ID
from telethon import TelegramClient
from telethon.errors import SessionPasswordNeededError

api_id = API_ID
api_hash = HASH_ID
# Можно получить на telegram.org

"""Здесь создается сессия для работы парсера через qr-код.
   Он нужен чтобы работать через ваш Telegram аккаунт.
   Дается ссылка для qr-кода чтобы на получить сам qr-код.
   Вводить ссылку можно через люой специальный сайт для получение qr-кодов"""
   

async def main():
    client = TelegramClient('telethon_session', api_id, api_hash)
    await client.connect()
    
    if not await client.is_user_authorized():
        print("\n Вход по qr-коду")
        print("Сканируйте QR-код в приложении Telegram для авторизации через пк.")
        
        qr = await client.qr_login()
        print(f"Ссылка для qr-кода: {qr.url}\n")
    
        
        while not await client.is_user_authorized():
            try:
                await qr.wait(timeout=60)
            except asyncio.TimeoutError:
                print("Время ожидания вышло")
            except SessionPasswordNeededError:
                print("Включена 2FA")
                password = input("Введите пароль: ")
                await client.sign_in(password=password)
                break
        
        print("Авторизация прошла, сессия создана")
    else:
        print("Вы уже авторизованы")
        
if __name__ == "__main__":
    asyncio.run(main())
    