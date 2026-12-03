import os
import telebot
import csv
from telebot import types
from dotenv import load_dotenv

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
    text = message.text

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
        bot.register_next_step_handler(message, save_name)
    else:
        answer = "Натисніть одну з кнопок нижче 👇"
    bot.send_message(message.chat.id, answer, reply_markup=main_keyboard())
    
def save_name(message):
    chat_id = message.chat.id
    name = message.text
    visitors[chat_id] = {"name" : name}
    bot.send_message(chat_id, f"Супер, {name}. Тепер вкажіть свій номер телефону")
    bot.register_next_step_handler(message, save_phone_number)

def save_phone_number(message):
    chat_id = message.chat.id
    number = message.text
    visitors[chat_id]["phone"] = number
    bot.send_message(chat_id, f"Ваш номер: {number}. Вкажіть на скількох осіб столик. Максиму 10")
    bot.register_next_step_handler(message, save_number_of_people)

def save_number_of_people(message):
    chat_id = message.chat.id
    number_of_people = message.text
    visitors[chat_id]["counts"] = number_of_people
    bot.send_message(chat_id, "Вкажіть зручний час для вас")
    bot.register_next_step_handler(message, save_time)

def save_time(message):
    chat_id = message.chat.id
    recordin_time = message.text
    visitors[chat_id]["time"] = recordin_time
    bot.send_message(chat_id,f"Вас успішно записано на: {recordin_time}, гарного відпочинку")


    
    file_existed = os.path.exists(file_path)    
    with open(file_path, "a", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        if not file_existed:
            writer.writerow(["Ім'я", "Номер телефону", "Кількість осіб", "Час запису"])
        writer.writerow([visitors[chat_id]["name"], visitors[chat_id]["phone"], visitors[chat_id]["counts"] , visitors[chat_id]["time"]])

print("Бот запущений ...")
bot.infinity_polling()

