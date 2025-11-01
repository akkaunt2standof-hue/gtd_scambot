import sqlite3
import json
import urllib.request
import urllib.parse
import time

# НАСТРОЙКИ БОТА
BOT_TOKEN = "8570976758:AAGBrXvS5S-W0lumrfslLE6si1Htm1dwl8U"
ADMIN_IDS = [1876773044]

# ССЫЛКИ НА ФОТО
SCAM_PHOTO_URL = "https://iimg.su/i/AFdHpU"  # Фото "СКАМ"
USER_PHOTO_URL = "https://iimg.su/i/vuJE2o"  # Фото "ПОЛЬЗОВАТЕЛЬ"
GARANT_PHOTO_URL = "https://iimg.su/i/b2CN4j"  # Фото "ГАРАНТЫ"

# Глобальные переменные
conn = None
user_states = {}
last_update_id = 0

# БАЗА ДАННЫХ
def init_db():
    global conn
    conn = sqlite3.connect('scam_database.db', check_same_thread=False)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS scammers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT UNIQUE,
            username TEXT,
            added_by INTEGER
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS guarantors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT UNIQUE,
            username TEXT,
            added_by INTEGER
        )
    ''')
    
    conn.commit()
    print("✅ База данных готова!")

# TELEGRAM API ФУНКЦИИ
def send_message(chat_id, text, reply_markup=None):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    
    data = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML"
    }
    
    if reply_markup:
        data["reply_markup"] = json.dumps(reply_markup)
    
    try:
        data = urllib.parse.urlencode(data).encode()
        req = urllib.request.Request(url, data=data)
        urllib.request.urlopen(req, timeout=3)
        return True
    except Exception as e:
        print(f"❌ Ошибка отправки: {e}")
        return False

def send_photo(chat_id, photo_url, caption=None, reply_markup=None):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendPhoto"
    
    data = {
        "chat_id": chat_id,
        "photo": photo_url
    }
    
    if caption:
        data["caption"] = caption
        data["parse_mode"] = "HTML"
    
    if reply_markup:
        data["reply_markup"] = json.dumps(reply_markup)
    
    try:
        data = urllib.parse.urlencode(data).encode()
        req = urllib.request.Request(url, data=data)
        urllib.request.urlopen(req, timeout=5)
        return True
    except Exception as e:
        print(f"❌ Ошибка отправки фото: {e}")
        return False

def get_updates(offset=None):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates"
    params = {"timeout": 5}
    
    if offset:
        params["offset"] = offset
    
    try:
        params_encoded = urllib.parse.urlencode(params)
        full_url = f"{url}?{params_encoded}"
        with urllib.request.urlopen(full_url, timeout=10) as response:
            return json.loads(response.read())
    except Exception as e:
        print(f"❌ Ошибка получения обновлений: {e}")
        return {"ok": True, "result": []}

# МЕНЮ - РАЗНЫЕ ДЛЯ АДМИНОВ И ПОЛЬЗОВАТЕЛЕЙ
def main_menu(user_id):
    if is_admin(user_id):
        # Меню для админов
        return {
            "keyboard": [
                [{"text": "🔍 Проверить на скам"}],
                [{"text": "➕ Добавить скамера"}, {"text": "✅ Гаранты скам базы"}],
                [{"text": "👥 Добавить гаранта"}]
            ],
            "resize_keyboard": True
        }
    else:
        # Меню для обычных пользователей
        return {
            "keyboard": [
                [{"text": "🔍 Проверить на скам"}],
                [{"text": "✅ Гаранты скам базы"}]
            ],
            "resize_keyboard": True
        }

def remove_keyboard():
    return {"remove_keyboard": True}

# ПРОВЕРКА АДМИНА
def is_admin(user_id):
    return user_id in ADMIN_IDS

# ПОИСК СКАМЕРОВ
def find_scammer(user_input):
    cursor = conn.cursor()
    clean_input = user_input.strip().lstrip('@')
    
    cursor.execute('''
        SELECT user_id, username FROM scammers 
        WHERE user_id = ? OR username = ? OR LOWER(username) = LOWER(?)
    ''', (clean_input, clean_input, clean_input))
    
    return cursor.fetchone()

# ПОИСК ГАРАНТА
def find_guarantor(user_input):
    cursor = conn.cursor()
    clean_input = user_input.strip().lstrip('@')
    
    cursor.execute('''
        SELECT user_id, username FROM guarantors 
        WHERE user_id = ? OR username = ? OR LOWER(username) = LOWER(?)
    ''', (clean_input, clean_input, clean_input))
    
    return cursor.fetchone()

# КНОПКИ ДЛЯ ПОСТА СКАМЕРА
def scammer_post_buttons():
    return {
        "inline_keyboard": [
            [
                {"text": "👤 Связь с владельцем", "url": "https://t.me/wxqson"},
                {"text": "🚨 Слить скамера", "url": "https://t.me/GTD_base/38"}
            ]
        ]
    }

# КНОПКИ ДЛЯ ЧИСТОГО ПОЛЬЗОВАТЕЛЯ
def clean_user_buttons():
    return {
        "inline_keyboard": [
            [
                {"text": "👤 Связь с владельцем", "url": "https://t.me/wxqson"},
                {"text": "🚨 Слить скамера", "url": "https://t.me/GTD_base/38"}
            ]
        ]
    }

# КНОПКИ ДЛЯ ГАРАНТА
def guarantor_buttons():
    return {
        "inline_keyboard": [
            [
                {"text": "👤 Связь с владельцем", "url": "https://t.me/wxqson"},
                {"text": "🚨 Слить скамера", "url": "https://t.me/GTD_base/38"}
            ]
        ]
    }

# ТЕКСТ ДЛЯ ФОТО СКАМЕРА (УБРАЛ USERNAME)
def create_scammer_caption(user_id):
    return f"""
🚨 <b>СЛИТЫЙ СКАМЕР</b> 🚨
━━━━━━━━━━━━━━━━━━━━

<b>ПОЛЬЗОВАТЕЛЬ:</b>
├ <b>ID:</b> <code>{user_id}</code>
└ <b>Статус:</b> ⚠️ <b>ОПАСНОСТЬ!</b>

<b>Советуем использовать гарантов для проведения сделок</b>

🔍 <i>Ищу в базе данных...</i>
❌ <b>Является скамером!</b>

<b>Обязательно проверяйте человека перед сделкой</b>
    """

# ТЕКСТ ДЛЯ ФОТО ЧИСТОГО ПОЛЬЗОВАТЕЛЯ (УБРАЛ USERNAME)
def create_clean_user_caption(user_input):
    clean_input = user_input.strip().lstrip('@')
    return f"""
✅ <b>ПРОВЕРКА ПОЛЬЗОВАТЕЛЯ</b>
━━━━━━━━━━━━━━━━━━━━

<b>ПОЛЬЗОВАТЕЛЬ:</b>
├ <b>Ник/ID:</b> {clean_input}
└ <b>Статус:</b> 🟢 <b>БЕЗОПАСНО</b>

<b>Советуем использовать гарантов для проведения сделок</b>

🔍 <i>Ищу в базе данных...</i>
✅ <b>Является обычным пользователем.</b>

<b>Обязательно проверяйте человека перед сделкой</b>
    """

# ТЕКСТ ДЛЯ ФОТО ГАРАНТА
def create_guarantor_caption(user_input, user_id):
    clean_input = user_input.strip().lstrip('@')
    return f"""
🛡️ <b>ПРОВЕРЕННЫЙ ГАРАНТ</b> 🛡️
━━━━━━━━━━━━━━━━━━━━

<b>ПОЛЬЗОВАТЕЛЬ:</b>
├ <b>Ник/ID:</b> {clean_input}
├ <b>ID:</b> <code>{user_id}</code>
└ <b>Статус:</b> ✅ <b>ГАРАНТ</b>

<b>Советуем использовать гарантов для проведения сделок</b>

🔍 <i>Ищу в базе данных...</i>
✅ <b>Является проверенным гарантом!</b>

<b>Обязательно проверяйте человека перед сделкой</b>
    """

# ТЕКСТ ДЛЯ ФОТО ГАРАНТОВ (список)
def create_guarantors_caption(guarantors_count):
    return f"""
🛡️ <b>ПРОВЕРЕННЫЕ ГАРАНТЫ</b> 🛡️
━━━━━━━━━━━━━━━━━━━━

<b>ГАРАНТЫ:</b>
├ <b>Всего гарантов:</b> {guarantors_count}
└ <b>Статус:</b> ✅ <b>ПРОВЕРЕНО</b>

<b>Советуем использовать гарантов для проведения сделок</b>

🔍 <i>Список проверенных гарантов</i>
✅ <b>С этими людьми можно безопасно работать!</b>

<b>Обязательно проверяйте человека перед сделкой</b>
    """

# ОСНОВНЫЕ ФУНКЦИИ БОТА
def handle_start(chat_id, user_id):
    send_message(chat_id,
        "👋 Добро пожаловать в <b>GTD ScamBase</b>!\n\n"
        "🚨 <b>СЛИВ СКАМЕРОВ</b> 🚨\n"
        "⚡ <b>Мгновенная проверка</b>\n"
        "🛡️ <b>Надежная база</b>",
        main_menu(user_id)
    )

def handle_check_scam(chat_id):
    send_message(chat_id,
        "🔍 <b>Отправьте ID пользователя или юзернейм для проверки:</b>\n\n"
        "📝 <b>Примеры:</b>\n"
        "• 123456789\n"
        "• @username\n"
        "• username",
        remove_keyboard()
    )

def handle_show_guarantors(chat_id, user_id):
    cursor = conn.cursor()
    cursor.execute('SELECT username, user_id FROM guarantors LIMIT 50')
    guarantors = cursor.fetchall()
    
    if guarantors:
        # Отправляем фото гарантов
        caption = create_guarantors_caption(len(guarantors))
        send_photo(chat_id, GARANT_PHOTO_URL, caption)
        
        # Отправляем список гарантов
        response = "🛡️ <b>ПРОВЕРЕННЫЕ ГАРАНТЫ:</b>\n━━━━━━━━━━━━━━━━━━━━\n\n"
        for i, (username, user_id_val) in enumerate(guarantors, 1):
            response += f"{i}. @{username} (ID: {user_id_val})\n"
        response += f"\n✅ <b>Всего: {len(guarantors)} гарантов</b>\n"
        response += "🟢 <b>С этими людьми можно безопасно работать!</b>"
    else:
        response = "📝 <b>Список гарантов пока пуст.</b>"
    
    send_message(chat_id, response)
    send_message(chat_id, "🔍 <b>Выберите действие:</b>", main_menu(user_id))

def handle_add_scammer(chat_id, user_id):
    if not is_admin(user_id):
        send_message(chat_id, "❌ <b>Нет прав!</b>", main_menu(user_id))
        return
    
    send_message(chat_id,
        "📝 <b>Добавление скамера:</b>\n\n"
        "🔧 <b>Формат:</b> <code>username user_id</code>\n\n"
        "📌 <b>Пример:</b>\n"
        "<code>scammer_user 123456789</code>",
        remove_keyboard()
    )

def handle_add_guarantor(chat_id, user_id):
    if not is_admin(user_id):
        send_message(chat_id, "❌ <b>Только для админов!</b>", main_menu(user_id))
        return
    
    send_message(chat_id,
        "👥 <b>Добавление гаранта:</b>\n\n"
        "🔧 <b>Формат:</b> <code>username user_id</code>\n\n"
        "📌 <b>Пример:</b>\n"
        "<code>trusted_user 987654321</code>",
        remove_keyboard()
    )

def handle_admin_panel(chat_id, user_id):
    if not is_admin(user_id):
        return
    
    markup = {
        "inline_keyboard": [
            [{"text": "📊 Статистика", "callback_data": "stats"}],
            [{"text": "👥 Добавить гаранта", "callback_data": "add_guarantor"}],
            [{"text": "🗑️ Удалить скамера", "callback_data": "delete_scammer"}]
        ]
    }
    
    send_message(chat_id, "⚙️ <b>ПАНЕЛЬ АДМИНИСТРАТОРА</b>", markup)

# ОБРАБОТКА ПРОВЕРКИ С ФОТО (ДОБАВИЛ ПРОВЕРКУ ГАРАНТОВ)
def process_check_input(chat_id, text, user_id):
    user_input = text.strip()
    
    # Сначала проверяем скамеров
    scammer = find_scammer(user_input)
    if scammer:
        user_id_val, username = scammer
        # Отправляем фото "СКАМ" с текстом и кнопками (только ID)
        caption = create_scammer_caption(user_id_val)
        send_photo(chat_id, SCAM_PHOTO_URL, caption, scammer_post_buttons())
    
    # Затем проверяем гарантов
    elif find_guarantor(user_input):
        guarantor = find_guarantor(user_input)
        user_id_val, username = guarantor
        # Отправляем фото "ГАРАНТ" с текстом и кнопками
        caption = create_guarantor_caption(user_input, user_id_val)
        send_photo(chat_id, GARANT_PHOTO_URL, caption, guarantor_buttons())
    
    # Если не скамер и не гарант - обычный пользователь
    else:
        # Отправляем фото "ПОЛЬЗОВАТЕЛЬ" с текстом и кнопками
        caption = create_clean_user_caption(user_input)
        send_photo(chat_id, USER_PHOTO_URL, caption, clean_user_buttons())
    
    send_message(chat_id, "🔍 <b>Выберите следующее действие:</b>", main_menu(user_id))

def process_scammer_input(chat_id, text, user_id):
    if not is_admin(user_id):
        return
    
    try:
        parts = text.strip().split()
        if len(parts) < 2:
            send_message(chat_id, "❌ <b>Формат:</b> username user_id")
            return
        
        username = parts[0].lstrip('@')
        user_id_val = parts[1]
        
        cursor = conn.cursor()
        try:
            cursor.execute(
                'INSERT INTO scammers (user_id, username, added_by) VALUES (?, ?, ?)',
                (user_id_val, username, user_id)
            )
            conn.commit()
            send_message(chat_id, f"✅ <b>Скамер добавлен:</b> @{username}")
        except sqlite3.IntegrityError:
            send_message(chat_id, "❌ <b>Уже в базе!</b>")
        
    except Exception as e:
        send_message(chat_id, f"❌ <b>Ошибка:</b> {e}")
    
    send_message(chat_id, "🔧 <b>Выберите действие:</b>", main_menu(user_id))

def process_guarantor_input(chat_id, text, user_id):
    if not is_admin(user_id):
        return
    
    try:
        parts = text.strip().split()
        if len(parts) < 2:
            send_message(chat_id, "❌ <b>Формат:</b> username user_id")
            return
        
        username = parts[0].lstrip('@')
        user_id_val = parts[1]
        
        cursor = conn.cursor()
        try:
            cursor.execute(
                'INSERT INTO guarantors (user_id, username, added_by) VALUES (?, ?, ?)',
                (user_id_val, username, user_id)
            )
            conn.commit()
            send_message(chat_id, f"✅ <b>Гарант добавлен:</b> @{username}")
        except sqlite3.IntegrityError:
            send_message(chat_id, "❌ <b>Гарант уже в базе!</b>")
        
    except Exception as e:
        send_message(chat_id, f"❌ <b>Ошибка:</b> {e}")
    
    send_message(chat_id, "🔧 <b>Выберите действие:</b>", main_menu(user_id))

def process_delete_scammer(chat_id, text, user_id):
    if not is_admin(user_id):
        return
    
    user_input = text.strip().lstrip('@')
    scammer = find_scammer(user_input)
    
    if scammer:
        user_id_val, username = scammer
        cursor = conn.cursor()
        cursor.execute('DELETE FROM scammers WHERE user_id = ?', (user_id_val,))
        conn.commit()
        send_message(chat_id, f"✅ <b>Скамер удален:</b> @{username}")
    else:
        send_message(chat_id, f"❌ <b>Не найден:</b> {user_input}")
    
    send_message(chat_id, "🔧 <b>Выберите действие:</b>", main_menu(user_id))

# CALLBACK ОБРАБОТЧИКИ
def handle_callback(chat_id, data, user_id):
    if data == "stats":
        show_stats(chat_id, user_id)
    elif data == "add_guarantor":
        handle_add_guarantor(chat_id, user_id)
        user_states[chat_id] = "waiting_guarantor"
    elif data == "delete_scammer":
        send_message(chat_id, "🗑️ <b>Введите ID или юзернейм скамера:</b>")
        user_states[chat_id] = "waiting_delete_scammer"

def show_stats(chat_id, user_id):
    cursor = conn.cursor()
    
    cursor.execute('SELECT COUNT(*) FROM scammers')
    scam_count = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM guarantors')
    guarantor_count = cursor.fetchone()[0]
    
    send_message(chat_id,
        f"📊 <b>СТАТИСТИКА БАЗЫ:</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"🚫 <b>Скамеров:</b> {scam_count}\n"
        f"✅ <b>Гарантов:</b> {guarantor_count}\n"
        f"👑 <b>Админов:</b> {len(ADMIN_IDS)}",
        main_menu(user_id)
    )

# ОБРАБОТКА СООБЩЕНИЙ
def process_message(message):
    chat_id = message["chat"]["id"]
    text = message.get("text", "")
    user_id = message["from"]["id"]
    
    print(f"📨 Сообщение: {text}")
    
    if text == "/start":
        handle_start(chat_id, user_id)
    
    elif text == "/admin":
        handle_admin_panel(chat_id, user_id)
    
    elif text == "🔍 Проверить на скам":
        handle_check_scam(chat_id)
        user_states[chat_id] = "waiting_check"
    
    elif text == "✅ Гаранты скам базы":
        handle_show_guarantors(chat_id, user_id)
    
    elif text == "➕ Добавить скамера":
        handle_add_scammer(chat_id, user_id)
        user_states[chat_id] = "waiting_scammer"
    
    elif text == "👥 Добавить гаранта":
        handle_add_guarantor(chat_id, user_id)
        user_states[chat_id] = "waiting_guarantor"
    
    # Обработка состояний
    elif chat_id in user_states:
        state = user_states[chat_id]
        if state == "waiting_check":
            process_check_input(chat_id, text, user_id)
            user_states.pop(chat_id, None)
        elif state == "waiting_scammer":
            process_scammer_input(chat_id, text, user_id)
            user_states.pop(chat_id, None)
        elif state == "waiting_guarantor":
            process_guarantor_input(chat_id, text, user_id)
            user_states.pop(chat_id, None)
        elif state == "waiting_delete_scammer":
            process_delete_scammer(chat_id, text, user_id)
            user_states.pop(chat_id, None)

# ГЛАВНЫЙ ЦИКЛ БОТА
def main():
    print("🚀 Запуск GTD ScamBase Bot...")
    init_db()
    
    global last_update_id
    
    while True:
        try:
            updates = get_updates(last_update_id)
            
            if updates.get("ok") and updates.get("result"):
                for update in updates["result"]:
                    last_update_id = update["update_id"] + 1
                    
                    if "message" in update:
                        process_message(update["message"])
                    
                    elif "callback_query" in update:
                        callback = update["callback_query"]
                        chat_id = callback["message"]["chat"]["id"]
                        user_id = callback["from"]["id"]
                        data = callback["data"]
                        handle_callback(chat_id, data, user_id)
            
            time.sleep(0.3)
            
        except Exception as e:
            print(f"❌ Ошибка: {e}")
            time.sleep(2)

if __name__ == "__main__":
    main()