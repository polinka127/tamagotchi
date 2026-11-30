import os
import random
import telebot
from telebot import types
from dotenv import load_dotenv

# Завантажуємо змінні оточення з файлу .env
load_dotenv()

# Зчитуємо токен бота (сам токен зберігається лише у файлі .env)
BOT_TOKEN = os.getenv("BOT_TOKEN")

# Перевіряємо, чи знайдено токен перед запуском
if not BOT_TOKEN:
    raise ValueError("Помилка: не знайдено BOT_TOKEN у файлі .env!")

# Ініціалізуємо бота
bot = telebot.TeleBot(BOT_TOKEN)

# Список із 5 випадкових реакцій на команду /feed (годування)
FEED_RESPONSES = [
    "Ням-ням! Піксельний улюбленець з'їв смачну рибку і замуркотів. Ситість відновлено!",
    "Хрум-хрум! Вихованець із задоволенням погриз хрустке печиво.",
    "Ура, обід! Твій улюбленець поїв і тепер радісно стрибає по екрану.",
    "Смакота! Вихованець випив теплого молока і вклався трохи подрімати.",
    "Дякую за турботу! Тепер у твого улюбленця повно енергії для нових ігор."
]

# Список із 5 випадкових реакцій на команду /play (гра)
PLAY_RESPONSES = [
    "Ти кинув улюбленцю гумовий м'ячик — він зловив його в повітрі! Настрій на висоті!",
    "Вихованець весело бігає за сонячним зайчиком по екрану. Щастя зашкалює!",
    "Ви погралися в хованки: улюбленець заховався за кнопку меню, але ти його знайшов!",
    "Улюбленець впіймав іграшковий бантик і гордо приніс його тобі. Настрій чудовий!",
    "Веселі стрибки вдалися на славу! Улюбленець трохи втомився, але дуже задоволений."
]


def create_main_menu() -> types.ReplyKeyboardMarkup:
    """Створює клавіатуру головного меню під полем вводу."""
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn_feed = types.KeyboardButton("/feed")
    btn_play = types.KeyboardButton("/play")
    btn_help = types.KeyboardButton("/help")
    btn_menu = types.KeyboardButton("/menu")
    keyboard.add(btn_feed, btn_play)
    keyboard.add(btn_help, btn_menu)
    return keyboard


def setup_bot_commands() -> None:
    """Реєструє команди у системному меню Telegram (кнопка Menu біля поля вводу)."""
    commands = [
        types.BotCommand("start", "Запустити віртуального улюбленця"),
        types.BotCommand("menu", "Відкрити меню керування"),
        types.BotCommand("feed", "Погодувати вихованця"),
        types.BotCommand("play", "Погратися з вихованцем"),
        types.BotCommand("help", "Показати інструкцію"),
    ]
    bot.set_my_commands(commands)


# Обробник команди /start — знайомство, запуск та показ меню
@bot.message_handler(commands=['start'])
def handle_start(message):
    welcome_text = (
        "Привіт! Я PocketPet Bot — твій віртуальний улюбленець.\n\n"
        "Я допоможу тобі трохи відпочити під час навчання. "
        "Обирай дію в меню нижче або введи /menu, щоб відкрити його знову."
    )
    bot.send_message(message.chat.id, welcome_text, reply_markup=create_main_menu())


# Обробник команди /menu — явний виклик меню
@bot.message_handler(commands=['menu'])
def handle_menu(message):
    menu_text = (
        "Головне меню PocketPet Bot:\n\n"
        "/feed — погодувати улюбленця\n"
        "/play — погратися з улюбленцем\n"
        "/help — переглянути довідку\n"
        "/menu — показати це меню"
    )
    bot.send_message(message.chat.id, menu_text, reply_markup=create_main_menu())


# Обробник команди /help — коротка інструкція
@bot.message_handler(commands=['help'])
def handle_help(message):
    help_text = (
        "Інструкція з догляду за улюбленцем:\n\n"
        "/start — запустити віртуального улюбленця та показати меню\n"
        "/menu — відкрити клавіатуру меню\n"
        "/help — показати список усіх команд\n"
        "/feed — погодувати вихованця та відновити ситість\n"
        "/play — погратися з вихованцем (м'ячик або бантик)"
    )
    bot.send_message(message.chat.id, help_text, reply_markup=create_main_menu())


# Обробник команди /feed — годування вихованця
@bot.message_handler(commands=['feed'])
def handle_feed(message):
    reaction = random.choice(FEED_RESPONSES)
    bot.send_message(message.chat.id, reaction, reply_markup=create_main_menu())


# Обробник команди /play — гра з вихованцем
@bot.message_handler(commands=['play'])
def handle_play(message):
    reaction = random.choice(PLAY_RESPONSES)
    bot.send_message(message.chat.id, reaction, reply_markup=create_main_menu())


# Запускаємо нескінченний цикл опитування серверів Telegram
if __name__ == "__main__":
    setup_bot_commands()
    print("PocketPet Bot успішно запущений...")
    bot.polling(none_stop=True)