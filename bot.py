import os
import json
import time
import sqlite3
import urllib.request
import urllib.parse
import urllib.error

==========================================

NEXORA HQ - Telegram Management Bot

Developer: Barbod Mahmoudi

==========================================

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
ADMIN_ID = os.getenv("ADMIN_ID", "").strip()

if not BOT_TOKEN:
raise RuntimeError("BOT_TOKEN is not configured.")

if not ADMIN_ID.isdigit():
raise RuntimeError("ADMIN_ID must be your numeric Telegram ID.")

ADMIN_ID = int(ADMIN_ID)

API = f"https://api.telegram.org/bot{BOT_TOKEN}/"
DB_FILE = "nexora_hq.db"

Products can be updated later.

PRODUCTS = [
"DANABOT AI",
"DANABOT EDU",
"DANABOT STUDIO",
]

TEXT = {
"fa": {
"choose": "به NEXORA HQ خوش آمدید.\nلطفاً زبان خود را انتخاب کنید:",
"selected": "زبان فارسی با موفقیت فعال شد.",
"menu": "به مرکز پشتیبانی NEXORA AI خوش آمدید.\nاز منوی زیر استفاده کنید.",
"help": "راهنمای NEXORA HQ\n\n/start - شروع ربات\n/help - راهنما\n/about - درباره ما\n/products - محصولات\n/support - پشتیبانی\n/bots - ربات‌های ما\n/contact - ارتباط با ما",
"about": "NEXORA AI یک مجموعه فناوری با هدف توسعه محصولات هوشمند و خدمات دیجیتال است.\n\nNEXORA HQ مرکز مدیریت و پشتیبانی محصولات این مجموعه است.",
"products": "محصولات NEXORA AI:\n\n" + "\n".join("• " + p for p in PRODUCTS),
"bots": "ربات‌های مجموعه NEXORA AI:\n\n" + "\n".join("• " + p for p in PRODUCTS),
"contact": "برای ارتباط با مدیریت و ارسال درخواست، از بخش پشتیبانی استفاده کنید.",
"support": "پیام خود را بنویسید یا ارسال کنید. درخواست شما برای مدیر NEXORA HQ فرستاده می‌شود.",
"sent": "درخواست شما برای پشتیبانی ارسال شد.",
"cancel": "عملیات لغو شد.",
"admin": "پنل مدیریت NEXORA HQ",
"admin_only": "این بخش مخصوص مدیر ربات است.",
"broadcast": "پیام موردنظر خود را بفرستید. این پیام برای تمام کاربران ربات ارسال خواهد شد.\n\nبرای لغو، /cancel را بفرستید.",
"broadcast_done": "ارسال همگانی تمام شد.\nموفق: {ok}\nناموفق: {bad}",
"reply_prompt": "پاسخ خود را ارسال کنید. پاسخ برای کاربر انتخاب‌شده فرستاده می‌شود.\n\nبرای لغو، /cancel را بفرستید.",
"reply_done": "پاسخ برای کاربر ارسال شد.",
"reply_failed": "ارسال پاسخ ناموفق بود.",
"stats": "آمار ربات\n\nتعداد کاربران: {count}",
"new_ticket": "درخواست پشتیبانی جدید\nشناسه کاربر: {uid}\nنام: {name}",
"unknown": "پیام دریافت شد. برای استفاده از امکانات، یکی از گزینه‌های منو را انتخاب کنید.",
"language": "تغییر زبان",
"support_button": "پشتیبانی",
"products_button": "محصولات",
"bots_button": "ربات‌های ما",
"about_button": "درباره ما",
"contact_button": "ارتباط با ما",
"help_button": "راهنما",
"admin_button": "پنل مدیریت",
"broadcast_button": "ارسال پیام همگانی",
"stats_button": "آمار کاربران",
"reply_button": "پاسخ به کاربر",
"reply_select": "برای پاسخ، از دکمه پاسخ زیر درخواست کاربر استفاده کنید.",
},
"en": {
"choose": "Welcome to NEXORA HQ.\nPlease select your language:",
"selected": "English has been successfully activated.",
"menu": "Welcome to NEXORA AI Support Center.\nPlease choose an option below.",
"help": "NEXORA HQ Help\n\n/start - Start the bot\n/help - Help\n/about - About us\n/products - Products\n/support - Support\n/bots - Our bots\n/contact - Contact us",
"about": "NEXORA AI is a technology organization focused on developing intelligent products and digital services.\n\nNEXORA HQ is the central management and support platform for its products.",
"products": "NEXORA AI Products:\n\n" + "\n".join("• " + p for p in PRODUCTS),
"bots": "NEXORA AI Bots:\n\n" + "\n".join("• " + p for p in PRODUCTS),
"contact": "To contact the management team or submit a request, please use the Support section.",
"support": "Please write or send your message. Your request will be forwarded to the NEXORA HQ administrator.",
"sent": "Your support request has been sent.",
"cancel": "Operation cancelled.",
"admin": "NEXORA HQ Admin Panel",
"admin_only": "This section is for the bot administrator only.",
"broadcast": "Send the message you want to broadcast. It will be delivered to all bot users.\n\nSend /cancel to cancel.",
"broadcast_done": "Broadcast completed.\nSuccessful: {ok}\nFailed: {bad}",
"reply_prompt": "Send your reply. It will be delivered to the selected user.\n\nSend /cancel to cancel.",
"reply_done": "Your reply has been sent to the user.",
"reply_failed": "The reply could not be delivered.",
"stats": "Bot Statistics\n\nTotal users: {count}",
"new_ticket": "New Support Request\nUser ID: {uid}\nName: {name}",
"unknown": "Message received. Please choose an option from the menu.",
"language": "Change language",
"support_button": "Support",
"products_button": "Products",
"bots_button": "Our Bots",
"about_button": "About Us",
"contact_button": "Contact Us",
"help_button": "Help",
"admin_button": "Admin Panel",
"broadcast_button": "Broadcast Message",
"stats_button": "User Statistics",
"reply_button": "Reply to User",
"reply_select": "To reply, use the Reply button below a support request.",
},
}

==========================================

DATABASE

==========================================

db = sqlite3.connect(DB_FILE, check_same_thread=False)
db.execute("""
CREATE TABLE IF NOT EXISTS users (
user_id INTEGER PRIMARY KEY,
language TEXT NOT NULL DEFAULT 'fa',
joined_at INTEGER NOT NULL
)
""")
db.commit()

user_states = {}
admin_state = None

def save_user(user_id):
db.execute(
"INSERT OR IGNORE INTO users (user_id, language, joined_at) VALUES (?, 'fa', ?)",
(user_id, int(time.time()))
)
db.commit()

def get_language(user_id):
row = db.execute(
"SELECT language FROM users WHERE user_id = ?",
(user_id,)
).fetchone()
return row[0] if row else "fa"

def set_language(user_id, language):
save_user(user_id)
db.execute(
"UPDATE users SET language = ? WHERE user_id = ?",
(language, user_id)
)
db.commit()

def get_users():
return [
row[0] for row in
db.execute("SELECT user_id FROM users").fetchall()
]

==========================================

TELEGRAM API

==========================================

def api(method, data=None):
url = API + method
payload = json.dumps(data or {}).encode("utf-8")
request = urllib.request.Request(
url,
data=payload,
headers={"Content-Type": "application/json"}
)
try:
with urllib.request.urlopen(request, timeout=60) as response:
result = json.loads(response.read().decode("utf-8"))
if not result.get("ok"):
raise RuntimeError(result.get("description", "Telegram API error"))
return result.get("result")
except urllib.error.HTTPError as error:
detail = error.read().decode("utf-8", errors="replace")
print("Telegram API error:", detail)
raise
except Exception as error:
print("Connection error:", error)
raise

def send_message(chat_id, message, keyboard=None):
data = {
"chat_id": chat_id,
"text": message
}
if keyboard:
data["reply_markup"] = keyboard
return api("sendMessage", data)

def copy_message(target_id, from_chat_id, message_id):
return api("copyMessage", {
"chat_id": target_id,
"from_chat_id": from_chat_id,
"message_id": message_id
})

def answer_callback(callback_id, message=""):
try:
api("answerCallbackQuery", {
"callback_query_id": callback_id,
"text": message
})
except Exception:
pass

==========================================

KEYBOARDS

==========================================

def language_keyboard():
return {
"inline_keyboard": [
[
{"text": "فارسی 🇮🇷", "callback_data": "lang:fa"},
{"text": "English 🇬🇧", "callback_data": "lang:en"}
]
]
}

def main_keyboard(user_id):
lang = get_language(user_id)
t = TEXT[lang]

rows = [
    [{"text": t["products_button"], "callback_data": "menu:products"}],
    [{"text": t["bots_button"], "callback_data": "menu:bots"}],
    [{"text": t["support_button"], "callback_data": "menu:support"}],
    [
        {"text": t["about_button"], "callback_data": "menu:about"},
        {"text": t["contact_button"], "callback_data": "menu:contact"}
    ],
    [
        {"text": t["help_button"], "callback_data": "menu:help"},
        {"text": t["language"], "callback_data": "menu:language"}
    ]
]

if user_id == ADMIN_ID:
    rows.append([
        {"text": t["admin_button"], "callback_data": "admin:panel"}
    ])

return {"inline_keyboard": rows}

def admin_keyboard():
t = TEXT[get_language(ADMIN_ID)]
return {
"inline_keyboard": [
[{"text": t["broadcast_button"], "callback_data": "admin:broadcast"}],
[{"text": t["stats_button"], "callback_data": "admin:stats"}],
[{"text": t["reply_button"], "callback_data": "admin:reply"}],
[{"text": "بازگشت" if get_language(ADMIN_ID) == "fa" else "Back",
"callback_data": "admin:back"}]
]
}

==========================================

BOT COMMANDS

==========================================

def register_commands():
fa_commands = [
{"command": "start", "description": "شروع ربات"},
{"command": "help", "description": "راهنما"},
{"command": "about", "description": "درباره ما"},
{"command": "products", "description": "محصولات"},
{"command": "support", "description": "پشتیبانی"},
{"command": "bots", "description": "ربات‌های ما"},
{"command": "contact", "description": "ارتباط با ما"},
]

en_commands = [
    {"command": "start", "description": "Start the bot"},
    {"command": "help", "description": "Help"},
    {"command": "about", "description": "About us"},
    {"command": "products", "description": "Products"},
    {"command": "support", "description": "Support"},
    {"command": "bots", "description": "Our bots"},
    {"command": "contact", "description": "Contact us"},
]

api("setMyCommands", {"commands": fa_commands})
api("setMyCommands", {
    "commands": en_commands,
    "language_code": "en"
})

==========================================

MESSAGE HANDLING

==========================================

def show_home(chat_id, user_id):
t = TEXT[get_language(user_id)]
send_message(chat_id, t["menu"], main_keyboard(user_id))

def show_admin(chat_id):
t = TEXT[get_language(ADMIN_ID)]
send_message(chat_id, t["admin"], admin_keyboard())

def handle_message(message):
global admin_state

chat = message.get("chat", {})
user = message.get("from", {})
user_id = user.get("id")
chat_id = chat.get("id")
message_id = message.get("message_id")

if not user_id or not chat_id:
    return

save_user(user_id)

text = message.get("text", "")
command = text.split()[0].split("@")[0] if text.startswith("/") else ""
lang = get_language(user_id)
t = TEXT[lang]

if command == "/cancel":
    if user_id == ADMIN_ID:
        admin_state = None
    else:
        user_states.pop(user_id, None)
    send_message(chat_id, t["cancel"], main_keyboard(user_id))
    return

if command == "/start":
    user_states.pop(user_id, None)
    send_message(chat_id, t["choose"], language_keyboard())
    return

if command == "/language":
    send_message(chat_id, t["choose"], language_keyboard())
    return

if command == "/help":
    send_message(chat_id, t["help"], main_keyboard(user_id))
    return

if command == "/about":
    send_message(chat_id, t["about"], main_keyboard(user_id))
    return

if command == "/products":
    send_message(chat_id, t["products"], main_keyboard(user_id))
    return

if command == "/bots":
    send_message(chat_id, t["bots"], main_keyboard(user_id))
    return

if command == "/support":
    user_states[user_id] = "support"
    send_message(chat_id, t["support"])
    return

if command == "/contact":
    send_message(chat_id, t["contact"], main_keyboard(user_id))
    return

# Admin broadcast mode
if user_id == ADMIN_ID and admin_state == "broadcast":
    admin_state = None
    users = get_users()
    ok = 0
    bad = 0

    for target in users:
        if target == ADMIN_ID:
            continue
        try:
            copy_message(target, chat_id, message_id)
            ok += 1
        except Exception:
            bad += 1

    send_message(
        ADMIN_ID,
        t["broadcast_done"].format(ok=ok, bad=bad),
        admin_keyboard()
    )
    return

# Admin reply mode
if user_id == ADMIN_ID and isinstance(admin_state, tuple):
    target_id = admin_state[1]
    admin_state = None
    try:
        copy_message(target_id, chat_id, message_id)
        send_message(ADMIN_ID, t["reply_done"], admin_keyboard())
    except Exception:
        send_message(ADMIN_ID, t["reply_failed"], admin_keyboard())
    return

# User support message
if user_id != ADMIN_ID and user_states.get(user_id) == "support":
    name = user.get("first_name", "Unknown")
    username = user.get("username", "")
    details = f"{name} (@{username})" if username else name

    ticket_keyboard = {
        "inline_keyboard": [[
            {
                "text": TEXT[get_language(ADMIN_ID)]["reply_button"],
                "callback_data": f"reply:{user_id}"
            }
        ]]
    }

    admin_lang = get_language(ADMIN_ID)
    admin_text = TEXT[admin_lang]["new_ticket"].format(
        uid=user_id,
        name=details
    )

    try:
        send_message(ADMIN_ID, admin_text, ticket_keyboard)
        copy_message(ADMIN_ID, chat_id, message_id)
        user_states.pop(user_id, None)
        send_message(chat_id, t["sent"], main_keyboard(user_id))
    except Exception:
        send_message(chat_id, t["reply_failed"])
    return

if user_id == ADMIN_ID:
    send_message(chat_id, t["admin"], admin_keyboard())
else:
    send_message(chat_id, t["unknown"], main_keyboard(user_id))

==========================================

CALLBACK HANDLING

==========================================

def handle_callback(callback):
global admin_state

callback_id = callback.get("id")
data = callback.get("data", "")
user = callback.get("from", {})
user_id = user.get("id")
message = callback.get("message", {})
chat_id = message.get("chat", {}).get("id")

if not user_id or not chat_id:
    answer_callback(callback_id)
    return

save_user(user_id)

if data.startswith("lang:"):
    language = data.split(":", 1)[1]
    if language not in ("fa", "en"):
        answer_callback(callback_id)
        return

    set_language(user_id, language)
    answer_callback(callback_id, TEXT[language]["selected"])
    show_home(chat_id, user_id)
    return

if data.startswith("menu:"):
    action = data.split(":", 1)[1]
    lang = get_language(user_id)
    t = TEXT[lang]

    if action == "language":
        send_message(chat_id, t["choose"], language_keyboard())
    elif action == "support":
        user_states[user_id] = "support"
        send_message(chat_id, t["support"])
    elif action in ("products", "bots", "about", "contact", "help"):
        send_message(chat_id, t[action], main_keyboard(user_id))

    answer_callback(callback_id)
    return

if data == "admin:panel":
    if user_id != ADMIN_ID:
        answer_callback(callback_id, TEXT[get_language(user_id)]["admin_only"])
        return
    answer_callback(callback_id)
    show_admin(chat_id)
    return

if data == "admin:broadcast":
    if user_id != ADMIN_ID:
        answer_callback(callback_id)
        return
    admin_state = "broadcast"
    answer_callback(callback_id)
    send_message(chat_id, TEXT[get_language(ADMIN_ID)]["broadcast"])
    return

if data == "admin:stats":
    if user_id != ADMIN_ID:
        answer_callback(callback_id)
        return
    count = len(get_users())
    lang = get_language(ADMIN_ID)
    send_message(
        chat_id,
        TEXT[lang]["stats"].format(count=count),
        admin_keyboard()
    )
    answer_callback(callback_id)
    return

if data == "admin:reply":
    if user_id != ADMIN_ID:
        answer_callback(callback_id)
        return
    send_message(
        chat_id,
        TEXT[get_language(ADMIN_ID)]["reply_select"],
        admin_keyboard()
    )
    answer_callback(callback_id)
    return

if data == "admin:back":
    if user_id == ADMIN_ID:
        answer_callback(callback_id)
        show_home(chat_id, user_id)
    else:
        answer_callback(callback_id)
    return

if data.startswith("reply:"):
    if user_id != ADMIN_ID:
        answer_callback(callback_id)
        return

    try:
        target_id = int(data.split(":", 1)[1])
    except ValueError:
        answer_callback(callback_id)
        return

    admin_state = ("reply", target_id)
    answer_callback(callback_id)
    send_message(
        chat_id,
        TEXT[get_language(ADMIN_ID)]["reply_prompt"]
    )
    return

answer_callback(callback_id)

==========================================

MAIN LOOP

==========================================

def main():
print("Starting NEXORA HQ...")
api("deleteWebhook", {"drop_pending_updates": True})
register_commands()
print("NEXORA HQ is running.")

offset = None

while True:
    try:
        updates = api("getUpdates", {
            "offset": offset,
            "timeout": 30,
            "allowed_updates": ["message", "callback_query"]
        })

        for update in updates:
            offset = update["update_id"] + 1

            try:
                if "message" in update:
                    handle_message(update["message"])
                elif "callback_query" in update:
                    handle_callback(update["callback_query"])
            except Exception as error:
                print("Update error:", error)

    except KeyboardInterrupt:
        print("NEXORA HQ stopped.")
        break
    except Exception as error:
        print("Polling error:", error)
        time.sleep(5)

if __name__ == "__main__":
    main()