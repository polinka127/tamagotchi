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

# Назви кнопок меню
BTN_FEED = "🍽 Погодувати"
BTN_PLAY = "🎾 Погратися"
BTN_HELP = "📖 Довідка"
BTN_MENU = "📋 Меню"

# Список із 5 випадкових реакцій на годування
FEED_RESPONSES = [
    "Ням-ням! Піксельний улюбленець з'їв смачну рибку і замуркотів. Ситість відновлено!",
    "Хрум-хрум! Вихованець із задоволенням погриз хрустке печиво.",
    "Ура, обід! Твій улюбленець поїв і тепер радісно стрибає по екрану.",
    "Смакота! Вихованець випив теплого молока і вклався трохи подрімати.",
    "Дякую за турботу! Тепер у твого улюбленця повно енергії для нових ігор."
]

# Список із 5 випадкових реакцій на гру
PLAY_RESPONSES = [
    "Ти кинув улюбленцю гумовий м'ячик — він зловив його в повітрі! Настрій на висоті!",
    "Вихованець весело бігає за сонячним зайчиком по екрану. Щастя зашкалює!",
    "Ви погралися в хованки: улюбленець заховався за кнопку меню, але ти його знайшов!",
    "Улюбленець впіймав іграшковий бантик і гордо приніс його тобі. Настрій чудовий!",
    "Веселі стрибки вдалися на славу! Улюбленець трохи втомився, але дуже задоволений."
]


def create_main_menu() -> types.ReplyKeyboardMarkup:
    """Створює клавіатуру головного меню з кнопками дій."""
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.add(
        types.KeyboardButton(BTN_FEED),
        types.KeyboardButton(BTN_PLAY)
    )
    keyboard.add(
        types.KeyboardButton(BTN_HELP),
        types.KeyboardButton(BTN_MENU)
    )
    return keyboard


def setup_bot_commands() -> None:
    """Реєструє команди у системному меню Telegram."""
    commands = [
        types.BotCommand("start", "Запустити віртуального улюбленця"),
        types.BotCommand("menu", "Відкрити меню керування"),
        types.BotCommand("feed", "Погодувати вихованця"),
        types.BotCommand("play", "Погратися з вихованцем"),
        types.BotCommand("help", "Показати інструкцію"),
    ]
    bot.set_my_commands(commands)


def send_feed_reaction(chat_id: int) -> None:
    """Відправляє випадкову реакцію на годування разом із меню."""
    reaction = random.choice(FEED_RESPONSES)
    bot.send_message(chat_id, reaction, reply_markup=create_main_menu())


def send_play_reaction(chat_id: int) -> None:
    """Відправляє випадкову реакцію на гру разом із меню."""
    reaction = random.choice(PLAY_RESPONSES)
    bot.send_message(chat_id, reaction, reply_markup=create_main_menu())


def send_help_message(chat_id: int) -> None:
    """Відправляє коротку інструкцію по роботі з улюбленцем."""
    help_text = (
        "Інструкція з догляду за улюбленцем:\n\n"
        f"• «{BTN_FEED}» — погодувати вихованця та відновити ситість\n"
        f"• «{BTN_PLAY}» — погратися з вихованцем (м'ячик або бантик)\n"
        f"• «{BTN_MENU}» — відкрити головне меню кнопок\n"
        f"• «{BTN_HELP}» — показати цю інструкцію"
    )
    bot.send_message(chat_id, help_text, reply_markup=create_main_menu())


def send_menu_message(chat_id: int) -> None:
    """Відправляє повідомлення з відкритим меню кнопок."""
    menu_text = "Обери дію на кнопках нижче:"
    bot.send_message(chat_id, menu_text, reply_markup=create_main_menu())


# Обробник команди /start — знайомство, запуск та показ меню
@bot.message_handler(commands=['start'])
def handle_start(message):
    welcome_text = (
        "Привіт! Я PocketPet Bot — твій віртуальний улюбленець.\n\n"
        "Я допоможу тобі трохи відпочити під час навчання. "
        "Обирай дію на кнопках меню нижче!"
    )
    bot.send_message(message.chat.id, welcome_text, reply_markup=create_main_menu())


# Слеш-команди залишаються доступними для зручності
@bot.message_handler(commands=['menu'])
def handle_menu_command(message):
    send_menu_message(message.chat.id)


@bot.message_handler(commands=['help'])
def handle_help_command(message):
    send_help_message(message.chat.id)


@bot.message_handler(commands=['feed'])
def handle_feed_command(message):
    send_feed_reaction(message.chat.id)


@bot.message_handler(commands=['play'])
def handle_play_command(message):
    send_play_reaction(message.chat.id)


# Обробники натискань на кнопки меню
@bot.message_handler(func=lambda message: message.text == BTN_FEED)
def handle_feed_button(message):
    send_feed_reaction(message.chat.id)


@bot.message_handler(func=lambda message: message.text == BTN_PLAY)
def handle_play_button(message):
    send_play_reaction(message.chat.id)


@bot.message_handler(func=lambda message: message.text == BTN_HELP)
def handle_help_button(message):
    send_help_message(message.chat.id)


@bot.message_handler(func=lambda message: message.text == BTN_MENU)
def handle_menu_button(message):
    send_menu_message(message.chat.id)


# Запускаємо нескінченний цикл опитування серверів Telegram
if __name__ == "__main__":
    setup_bot_commands()
    print("PocketPet Bot успішно запущений...")
    bot.polling(none_stop=True)