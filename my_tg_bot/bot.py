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
BTN_MENU = "📋 Меню"
BTN_FEED = "🍽 Погодувати"
BTN_PLAY = "🎾 Погратися"
BTN_STATUS = "📊 Ситість"
BTN_HELP = "📖 Довідка"

# Назви кнопок вибору іграшки
TOY_BALL = "⚽ М'ячик"
TOY_BOW = "🎀 Бантик"
TOY_LASER = "☀️ Сонячний зайчик"
BTN_BACK = "⬅️ Назад до меню"

# Налаштування ситості
INITIAL_SATIETY = 50
MIN_SATIETY = 0
MAX_SATIETY = 100
FEED_GAIN = 20
PLAY_COST = 20

# Словник для зберігання рівня ситості по кожному chat_id
satiety_by_chat: dict[int, int] = {}

# Список із 5 випадкових реакцій на годування
FEED_RESPONSES = [
    "Ням-ням! Піксельний улюбленець з'їв смачну рибку і замуркотів.",
    "Хрум-хрум! Вихованець із задоволенням погриз хрустке печиво.",
    "Ура, обід! Твій улюбленець поїв і тепер радісно стрибає по екрану.",
    "Смакота! Вихованець випив теплого молока і вклався трохи подрімати.",
    "Дякую за турботу! Тепер у твого улюбленця повно енергії для нових ігор."
]

# Реакції на кожну іграшку окремо
TOY_RESPONSES = {
    TOY_BALL: [
        "Ти кинув улюбленцю м'ячик — він спритно зловив його в повітрі! Настрій на висоті!",
        "Улюбленець кілька хвилин ганяв м'ячик по кімнаті й задоволено виляє хвостом!"
    ],
    TOY_BOW: [
        "Улюбленець впіймав іграшковий бантик і гордо приніс його тобі. Щастя зашкалює!",
        "Ви погралися з бантиком у хованки — улюбленець у захваті від такої гри!"
    ],
    TOY_LASER: [
        "Вихованець весело бігає за сонячним зайчиком по екрану. Енергія б'є ключем!",
        "Веселі стрибки за сонячним зайчиком вдалися на славу! Настрій чудовий!"
    ]
}


def get_satiety(chat_id: int) -> int:
    """Повертає поточний рівень ситості для чату."""
    if chat_id not in satiety_by_chat:
        satiety_by_chat[chat_id] = INITIAL_SATIETY
    return satiety_by_chat[chat_id]


def get_satiety_status_text(satiety: int) -> str:
    """Повертає текстовий опис стану ситості."""
    if satiety == 0:
        return "Улюбленець дуже зголоднів! Йому терміново потрібен перекус."
    if satiety < 40:
        return "Улюбленець починає хотіти їсти."
    if satiety < 80:
        return "Ситість у нормі, улюбленець бадьорий."
    if satiety < MAX_SATIETY:
        return "Улюбленець майже повністю ситий."
    return "Улюбленець ситий на максимум!"


def create_start_menu() -> types.ReplyKeyboardMarkup:
    """Створює стартову клавіатуру лише з однією кнопкою «Меню»."""
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.add(types.KeyboardButton(BTN_MENU))
    return keyboard


def create_action_menu() -> types.ReplyKeyboardMarkup:
    """Створює клавіатуру з кнопками дій після натискання «Меню»."""
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.add(
        types.KeyboardButton(BTN_FEED),
        types.KeyboardButton(BTN_PLAY)
    )
    keyboard.add(
        types.KeyboardButton(BTN_STATUS),
        types.KeyboardButton(BTN_HELP)
    )
    keyboard.add(
        types.KeyboardButton(BTN_MENU)
    )
    return keyboard


def create_toy_menu() -> types.ReplyKeyboardMarkup:
    """Створює клавіатуру вибору іграшки."""
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.add(
        types.KeyboardButton(TOY_BALL),
        types.KeyboardButton(TOY_BOW)
    )
    keyboard.add(
        types.KeyboardButton(TOY_LASER),
        types.KeyboardButton(BTN_BACK)
    )
    return keyboard


def setup_bot_commands() -> None:
    """Реєструє команди у системному меню Telegram."""
    commands = [
        types.BotCommand("start", "Запустити віртуального улюбленця"),
        types.BotCommand("menu", "Відкрити меню керування"),
        types.BotCommand("feed", "Погодувати вихованця"),
        types.BotCommand("play", "Обрати іграшку для гри"),
        types.BotCommand("status", "Перевірити рівень ситості"),
        types.BotCommand("help", "Показати інструкцію"),
    ]
    bot.set_my_commands(commands)


def send_satiety_status(chat_id: int) -> None:
    """Відправляє поточний рівень ситості улюбленця."""
    current_satiety = get_satiety(chat_id)
    description = get_satiety_status_text(current_satiety)
    text = f"Рівень ситості: {current_satiety}%\n{description}"
    bot.send_message(chat_id, text, reply_markup=create_action_menu())


def send_feed_reaction(chat_id: int) -> None:
    """Збільшує ситість на 20% (до 100%) та надсилає реакцію."""
    current_satiety = get_satiety(chat_id)

    if current_satiety >= MAX_SATIETY:
        text = (
            "Улюбленець уже повністю ситий і відмовляється від їжі!\n"
            f"Рівень ситості: {current_satiety}%"
        )
        bot.send_message(chat_id, text, reply_markup=create_action_menu())
        return

    new_satiety = min(MAX_SATIETY, current_satiety + FEED_GAIN)
    satiety_by_chat[chat_id] = new_satiety

    reaction = random.choice(FEED_RESPONSES)
    text = f"{reaction}\nРівень ситості: {new_satiety}%"
    bot.send_message(chat_id, text, reply_markup=create_action_menu())


def send_toy_choice_menu(chat_id: int) -> None:
    """Пропонує обрати іграшку за допомогою кнопок."""
    text = "Обери, чим будемо гратися сьогодні:"
    bot.send_message(chat_id, text, reply_markup=create_toy_menu())


def send_play_reaction(chat_id: int, toy: str) -> None:
    """Зменшує ситість на 20% (не нижче 0%) та відправляє реакцію на гру."""
    current_satiety = get_satiety(chat_id)
    new_satiety = max(MIN_SATIETY, current_satiety - PLAY_COST)
    satiety_by_chat[chat_id] = new_satiety

    reaction = random.choice(TOY_RESPONSES[toy])
    text = f"{reaction}\nРівень ситості: {new_satiety}%"
    bot.send_message(chat_id, text, reply_markup=create_action_menu())


def send_help_message(chat_id: int) -> None:
    """Відправляє коротку інструкцію по роботі з улюбленцем."""
    current_satiety = get_satiety(chat_id)
    help_text = (
        f"Поточний рівень ситості: {current_satiety}%\n\n"
        "Інструкція з догляду за улюбленцем:\n\n"
        f"• «{BTN_FEED}» — погодувати вихованця (+{FEED_GAIN}% ситості, максимум {MAX_SATIETY}%)\n"
        f"• «{BTN_PLAY}» — обрати іграшку й погратися (-{PLAY_COST}% ситості, мінімум {MIN_SATIETY}%)\n"
        f"• «{BTN_STATUS}» — перевірити рівень ситості\n"
        f"• «{BTN_HELP}» — показати цю інструкцію\n"
        f"• «{BTN_MENU}» — ще раз показати меню кнопок"
    )
    bot.send_message(chat_id, help_text, reply_markup=create_action_menu())


def send_menu_message(chat_id: int) -> None:
    """Відкриває основне меню з кнопками дій."""
    current_satiety = get_satiety(chat_id)
    menu_text = f"Рівень ситості: {current_satiety}%\nОбери дію на кнопках нижче:"
    bot.send_message(chat_id, menu_text, reply_markup=create_action_menu())


# Обробник команди /start — показує лише кнопку «Меню»
@bot.message_handler(commands=['start'])
def handle_start(message):
    get_satiety(message.chat.id)
    welcome_text = (
        "Привіт! Я PocketPet Bot — твій віртуальний улюбленець.\n\n"
        f"Натисни «{BTN_MENU}» внизу, щоб відкрити дії."
    )
    bot.send_message(message.chat.id, welcome_text, reply_markup=create_start_menu())


# Слеш-команди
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
    send_toy_choice_menu(message.chat.id)


@bot.message_handler(commands=['status'])
def handle_status_command(message):
    send_satiety_status(message.chat.id)


# Обробники натискань на кнопки меню дій
@bot.message_handler(func=lambda message: message.text == BTN_MENU)
def handle_menu_button(message):
    send_menu_message(message.chat.id)


@bot.message_handler(func=lambda message: message.text == BTN_FEED)
def handle_feed_button(message):
    send_feed_reaction(message.chat.id)


@bot.message_handler(func=lambda message: message.text == BTN_PLAY)
def handle_play_button(message):
    send_toy_choice_menu(message.chat.id)


@bot.message_handler(func=lambda message: message.text == BTN_STATUS)
def handle_status_button(message):
    send_satiety_status(message.chat.id)


@bot.message_handler(func=lambda message: message.text == BTN_HELP)
def handle_help_button(message):
    send_help_message(message.chat.id)


# Обробники натискань на кнопки вибору іграшки
@bot.message_handler(func=lambda message: message.text in TOY_RESPONSES)
def handle_toy_choice(message):
    send_play_reaction(message.chat.id, message.text)


@bot.message_handler(func=lambda message: message.text == BTN_BACK)
def handle_back_button(message):
    send_menu_message(message.chat.id)


# Запускаємо нескінченний цикл опитування серверів Telegram
if __name__ == "__main__":
    setup_bot_commands()
    print("PocketPet Bot успішно запущений...")
    bot.polling(none_stop=True)