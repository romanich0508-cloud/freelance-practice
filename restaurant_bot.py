import os
import telebot
import csv
from telebot import types
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()
TOKEN = os.getenv("BOT_CATCHER_TOKEN")
file_path = "Catcher.csv"
bot = telebot.TeleBot(TOKEN)
visitors = {}


def main_keyboard():
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.add("☕ Меню", "📍 Адреса")
    keyboard.add("🕒 Години роботи", "📞 Контакти")
    keyboard.add("📝 Здійснити запис")
    return keyboard

@bot.message_handler(commands=["start"])
def send_welcome(message):
    chat_id = message.chat.id
    bot.send_message(chat_id, "Вітаємо в ресторані Сніжинка!!👋 Тут ви можете оглянути наше меню☕, дізнатись адресу📍, години роботи🕒, наші контакти📞 та здійснити запис📝. Будь ласка, оберіть послугу 👇",  reply_markup=main_keyboard())

@bot.message_handler(content_types=["text"])
def handle_text(message):
    chat_id = message.chat.id
    text = message.text
    keyboard = main_keyboard()
    if text == "☕ Меню":
        answer = "Еспресо: 50 грн\nКапучино: 70 грн\nЛатте: 75 грн\nЧізкейк: 90 грн"
    elif text == "📍 Адреса":
        answer = "Вул. Львівська, 1"
    elif text == "🕒 Години роботи":
        answer = "Щодня з 8:00 до 21:00"
    elif text == "📞 Контакти":
        answer = "+380 00 000 0000"
    elif text == "📝 Здійснити запис":
        answer = "Вкажіть ваше Ім'я та прізвище👇"
        keyboard = types.ReplyKeyboardRemove()
        bot.register_next_step_handler(message, save_name)
    else:
        answer = "Натисніть одну з кнопок нижче 👇"
    bot.send_message(chat_id, answer, reply_markup=keyboard)
    
def save_name(message):
    chat_id = message.chat.id
    name = message.text
    if name is None:
        bot.send_message(chat_id, "Введіть ім'я літерами, будь ласка")
        bot.register_next_step_handler(message, save_name)
        return
    clean = name.replace(" ", "").replace("-", "").replace("'", "")
    if not clean.isalpha():
        bot.send_message(chat_id, "Введіть ім'я літерами, будь ласка")
        bot.register_next_step_handler(message, save_name)
        return
    visitors[chat_id] = {"name" : name.strip()}
    bot.send_message(chat_id, f"Супер, {name}. Тепер вкажіть свій номер телефону")
    bot.register_next_step_handler(message, save_phone_number)

def save_phone_number(message):
    chat_id = message.chat.id
    number = message.text
    if number is None:
        bot.send_message(chat_id, "Введіть номер цифрами, будь ласка")
        bot.register_next_step_handler(message, save_phone_number)
        return
    clean_number = number.replace("+", "").replace(" ", "")
    if not clean_number.isdigit():
        bot.send_message(chat_id, "Введіть номер цифрами, будь ласка")
        bot.register_next_step_handler(message, save_phone_number)
        return
    visitors[chat_id]["phone"] = clean_number
    bot.send_message(chat_id, f"Ваш номер: {clean_number}. Вкажіть на скільки осіб столик. Від 1 до 10")
    bot.register_next_step_handler(message, save_number_of_people)

def save_number_of_people(message):
    chat_id = message.chat.id
    number_of_people = message.text
    if number_of_people is None or not number_of_people.isdigit():
        bot.send_message(chat_id, "Введіть кількість цифрами будь ласка")
        bot.register_next_step_handler(message, save_number_of_people)
        return
    num_of_people = int(number_of_people)
    if num_of_people < 1 or num_of_people > 10:
        bot.send_message(chat_id, "Кількість має бути не менше 1, та не більше 10")
        bot.register_next_step_handler(message, save_number_of_people)
        return
    visitors[chat_id]["counts"] = number_of_people
    bot.send_message(chat_id, "Вкажіть зручний час для вас Формат: ДД.ММ.РРРР ГГ:ХВ, наприклад 25.12.2005 18:30 ")
    bot.register_next_step_handler(message, save_time)

def save_time(message):
    chat_id = message.chat.id
    recording_time = message.text
    now = datetime.now()

    if recording_time is None:
        bot.send_message(chat_id, "Введіть час цифрами, будь ласка")
        bot.register_next_step_handler(message, save_time)
        return
    try:
         time = datetime.strptime(recording_time.strip(), "%d.%m.%Y %H:%M")
    except ValueError:
        bot.send_message(chat_id, "Формат: ДД.ММ.РРРР ГГ:ХВ, наприклад 25.12.2005 18:30")
        bot.register_next_step_handler(message, save_time)
        return
    if time < now:
         bot.send_message(chat_id, "Введіть дату на майбутнє")
         bot.register_next_step_handler(message, save_time)
         return
    visitors[chat_id]["time"] = time
   

    
    file_existed = os.path.exists(file_path)    
    with open(file_path, "a", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        if not file_existed:
            writer.writerow(["Ім'я", "Номер телефону", "Кількість осіб", "Час запису"])
        writer.writerow([visitors[chat_id]["name"], visitors[chat_id]["phone"], visitors[chat_id]["counts"] , visitors[chat_id]["time"]])
    bot.send_message(chat_id,f"Вас успішно записано на: {recording_time}, гарного відпочинку", reply_markup=main_keyboard())

print("Бот запущений ...")
bot.infinity_polling()

