import telebot
from telebot import types
import random
import datetime
import pytz

TOKEN = "8461059351:AAHudkFAIjzthjb3-PCb12LT0pVT_gkogbM"
bot = telebot.TeleBot(TOKEN)

# Хранилище заметок в оперативной памяти
user_notes = {}

def get_multiplication_table():
    table = "✖️ Таблица умножения\n\n"
    for i in range(1, 11):
        line = ""
        for j in range(1, 11):
            line += f"{i * j:3} "
        table += f"{line}\n"
    return table

@bot.message_handler(commands=['start'])
def start(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(types.KeyboardButton("📊 Калькулятор"), types.KeyboardButton("✖️ Таблица умножения"))
    markup.add(types.KeyboardButton("📝 Заметки"), types.KeyboardButton("🎲 Число"))
    markup.add(types.KeyboardButton("⏰ Время мира"), types.KeyboardButton("ℹ️ Помощь"))

    bot.send_message(message.chat.id, "Бот готов к работе! Выбери действие:", reply_markup=markup)

# --- БЛОК ВРЕМЕНИ ---
@bot.message_handler(func=lambda m: m.text == "⏰ Время мира")
def time_menu(message):
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("🇷🇺 МСК", callback_data="t_Europe/Moscow"),
        types.InlineKeyboardButton("🇺🇦 Киев", callback_data="t_Europe/Kyiv"),
        types.InlineKeyboardButton("🇯🇵 Токио", callback_data="t_Asia/Tokyo"),
        types.InlineKeyboardButton("🇩🇪 Берлин", callback_data="t_Europe/Berlin"),
        types.InlineKeyboardButton("🇺🇸 Нью-Йорк", callback_data="t_America/New_York")
    )
    bot.send_message(message.chat.id, "Где смотрим время?", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith('t_'))
def callback_time(call):
    tz_name = call.data.replace("t_", "")
    tz = pytz.timezone(tz_name)
    now = datetime.datetime.now(tz)
    bot.answer_callback_query(call.id)
    bot.edit_message_text(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        text=f"📍 {tz_name}\n⏰ {now.strftime('%H:%M:%S')}\n📅 {now.strftime('%d.%m.%Y')}",
        reply_markup=call.message.reply_markup
    )

# --- БЛОК ЗАМЕТОК ---
@bot.message_handler(func=lambda m: m.text == "📝 Заметки")
def notes_menu(message):
    markup = types.InlineKeyboardMarkup()
    markup.add(
        types.InlineKeyboardButton("➕ Добавить", callback_data="n_add"),
        types.InlineKeyboardButton("📜 Показать", callback_data="n_show")
    )
    bot.send_message(message.chat.id, "Твои заметки:", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith('n_'))
def callback_notes(call):
    if call.data == "n_add":
        msg = bot.send_message(call.message.chat.id, "Введите текст заметки:")
        bot.register_next_step_handler(msg, save_note)
    elif call.data == "n_show":
        uid = call.from_user.id
        if uid in user_notes and user_notes[uid]:
            res = "\n".join([f"• {n}" for n in user_notes[uid]])
            bot.send_message(call.message.chat.id, f"Твой список:\n{res}")
        else:
            bot.send_message(call.message.chat.id, "Список пуст.")
    bot.answer_callback_query(call.id)

def save_note(message):
    uid = message.from_user.id
    if uid not in user_notes: user_notes[uid] = []
    user_notes[uid].append(message.text)
    bot.send_message(message.chat.id, "✅ Заметка сохранена")

# --- БЛОК КАЛЬКУЛЯТОРА ---
@bot.message_handler(func=lambda m: m.text == "📊 Калькулятор")
def ask_calc(message):
    bot.send_message(message.chat.id, "Отправь мне пример (например: 15 * 4 + 10):")
    bot.register_next_step_handler(message, do_calc)

def do_calc(message):
    try:
        # Разрешаем только цифры, знаки операций и скобки
        text = message.text.replace(',', '.')
        allowed = "0123456789+-*/.() "
        if all(c in allowed for c in text):
                    result = eval(text)
                    bot.send_message(message.chat.id, f"📊 Результат: {result}", parse_mode="Markdown")
        else:
            bot.send_message(message.chat.id, "❌ Ошибка: пиши только цифры и знаки (+, -, *, /)")
    except Exception:
        bot.send_message(message.chat.id, "❌ Не удалось посчитать. Проверь пример!")

# --- ПРОЧЕЕ ---
@bot.message_handler(content_types=['text'])
def other_btns(message):
    if message.text == "✖️ Таблица умножения":
        bot.send_message(message.chat.id, get_multiplication_table(), parse_mode="Markdown")
    elif message.text == "🎲 Число":
        bot.send_message(message.chat.id, f"🎲 Выпало: {random.randint(1, 100)}")
    elif message.text == "ℹ️ Помощь":
        bot.send_message(message.chat.id, "Просто нажимай на кнопки в меню!")

print("бот запущен...")
bot.infinity_polling()