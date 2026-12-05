import asyncio
import random
from openpyxl import Workbook
from telethon import TelegramClient
from telethon.errors import FloodWaitError
from telethon.tl.functions.users import GetFullUserRequest
from telethon.tl.types import UserStatusOnline, UserStatusRecently

API_ID = "" 
HASH_ID = ""
# API_ID и HASH_ID можно получить на telegram.org
TARGET_CHAT = ""  # Сюда можно вставлять Любую ссылку, с @ или без

PROXY = {
    "scheme": "socks5",  # Или "http", если имеется HTTP-прокси
    "hostname": "185.233.11.22",  # Сюда пишем IP
    "port": 1080,  # Порт (число без кавычек)
    "username": "my_proxy_login",  # Логин
    "password": "my_proxy_password",  # Пароль
}
# прокси можно не писать,если вы будете работать через впн

KEYWORDS = [""]  # Если оставить пустым "", соберет абсолютно всех

# Переназначаем для Telethon
api_id = API_ID
api_hash = HASH_ID
proxy = PROXY


async def main():
    # Запускаем сессию с прокси или впн
    async with TelegramClient(
        "telethon_session", api_id, api_hash) as app:

        # --- БЛОК АВТОМАТИЧЕСКОЙ ОБРАБОТКИ ССЫЛКИ ---
        chat_identifier = TARGET_CHAT.strip()

        # 1. Для приватной инвайт-ссылки
        if "t.me/+" in chat_identifier or "t.me/joinchat/" in chat_identifier:
            print(
                "[*] Обнаружена инвайт-ссылка. Пробую зайти в приватный чат..."
            )
            try:
                from telethon.tl.functions.messages import (
                    ImportChatInviteRequest,
                )

                invite_hash = chat_identifier.split("/")[-1].replace("+", "")
                await app(ImportChatInviteRequest(invite_hash))
                print("[+] Успешный вход в приватный чат!")
            except Exception as e:
                if "USER_ALREADY_PARTICIPANT" in str(e):
                    print("[+] Вы уже состоите в этом чате.")
                else:
                    print(f"[-] Не удалось войти: {e}")

        # 2. Для публичная веб-ссылки
        elif "t.me/" in chat_identifier:
            chat_identifier = chat_identifier.split("/")[-1]

        # 3. Очищаем от знака @
        chat_identifier = chat_identifier.replace("@", "")

        print(f"Начинаю сбор активных пользователей из чата: {chat_identifier}...")

        # Создание БД excel
        wb = Workbook()
        ws = wb.active
        ws.title = "Users"
        ws.append(["ID", "Username", "Имя", "Фамилия", "Статус", "Bio"])

        count = 0
        saved_count = 0

        # Парсим по очищенному идентификатору
        async for user in app.iter_participants(chat_identifier):
            count += 1

            if count % 100 == 0:
                await asyncio.sleep(random.uniform(1.5, 3.0))

            # Проверка активности пользователя (был в 00:00 или был недавно)
            if not isinstance(user.status, (UserStatusOnline, UserStatusRecently)):
                continue

            # Определяем текстовый статус для записи в Excel
            status_text = (
                "Онлайн" if isinstance(user.status, UserStatusOnline) else "Был недавно"
            )

            try:
                # Делаем запрос через объект "app"
                full_info = await app(GetFullUserRequest(user.id))
                bio = (
                    full_info.full_user.about if full_info.full_user.about else ""
                )
            except FloodWaitError as e:
                print(f"\n[!] Лимит флуда. Спим {e.seconds} секунд...")
                await asyncio.sleep(e.seconds + 2)
                full_info = await app(GetFullUserRequest(user.id))
                bio = (
                    full_info.full_user.about if full_info.full_user.about else ""
                )
            except Exception:
                bio = ""

            # Фильтр по словам
            bio_lower = bio.lower()
            if not any(word in bio_lower for word in KEYWORDS):
                continue

            # Форматируем юзернейм
            username = f"@{user.username}" if user.username else "Нет юзернейма"

            # Сохранение все 6 колонок, включая статус
            ws.append(
                [
                    user.id,
                    username,
                    user.first_name or "",
                    user.last_name or "",
                    status_text,
                    bio,
                ]
            )
            saved_count += 1

            print(
                f"[{saved_count}] Добавлен: {username} | {bio} "
            )
            
            if saved_count % 50 == 0:
                # Вырезка имени для чистого названия файла
                clean_name = "".join(c for c in chat_identifier if c.isalnum() or c in ('_', '-'))
        
                # Если имя чата почему-то оказалось пустым, дается стандартное название
                if not clean_name:
                    clean_name = "telegram_users"
            
                # Строго принудительно добавление расширение .xlsx
                filename = f"parsed_{clean_name}.xlsx"
        
                # Сохранение Excel
                wb.save(filename)
        
                print(f"\n[+] Сбор полностью завершен!")
                print(f"[+] Всего проверено участников: {count}")
                print(f"[+] Данные успешно записаны в файл: {filename}")
            
# Запуск
if __name__ == "__main__":
    asyncio.run(main())

