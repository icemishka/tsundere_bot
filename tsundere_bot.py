import telebot
from telebot import types

with open("token.txt", "r", encoding="utf-8") as f:
    token = f.readline().strip()
bot = telebot.TeleBot(token)
user_data = {}
questions = [{"text": "Тебя назвали дураком - твоя реакция?", "options": [("Обижусь", 2), ("Проигнорирую", 1), ("Сам дурак!", 3)]},
             {"text": "Ты пришел домой после тяжелого дня. Что выберешь посмотреть?", "options": [("Японскую мультипликацию", 2), ("Телесериал", 1), ("Ничего, пойду спать", 3)]},
             {"text": "Какой подарочек на Новый Год хочешь?", "options": [("Деньги", 1), ("Плюшевого мишку!", 3), ("Настоящий верити", 2)]},
             {"text": "Что тебе больше всего нравится в людях?", "options": [("Честность", 2), ("Чувство юмора", 1), ("Умение заботиться", 3)]},
             {"text": "Представь, что одна из нижепредставленных отраслей науки будет твоим основным предметов изучения на ближайшие 3 года. Какую выберешь?", "options": [("Астрофизика", 3), ("Лингвистика", 2), ("Климатология", 1)]},
             {"text": "Какую суперспособность и дефект ты бы выбрал?", "options": [("Чтение мыслей, но только черепах", 3), ("Высокая скорость по дороге в Эфиопию", 1), ("Уметь летать, но не приземляться", 2)]},
             {"text": "Дурак, я не с тобой говорю!", "options": [("Я же цундере", 2), ("Ты не прекрасный принц!", 3), ("Что", 1)]},
             {"text": "Что произойдет через три дня?", "options": [("Что-то", 3), ("Я обижусь, если продолжишь бесить меня", 2), ("Я не знаю", 1)]}
             ]
max_score = 24

def send_question(chat_id, step):
    q = questions[step]
    markup = types.InlineKeyboardMarkup()
    for index, option in enumerate(q["options"]):
        btn_text = option[0]
        btn_score = option[1]
        callback_data = f"{step}_{btn_score}"
        btn = types.InlineKeyboardButton(text = btn_text, callback_data = callback_data)
        markup.add(btn)
    bot.send_message(chat_id, q["text"], reply_markup = markup)

@bot.message_handler(commands = ["start"])
def start_message(message):
    chat_id = message.chat.id
    user_data[chat_id] = {"state": "waiting", "score": 0}
    markup = types.InlineKeyboardMarkup()
    btn_start = types.InlineKeyboardButton(text = "Начать тест", callback_data = "start_quiz")
    markup.add(btn_start)
    bot.send_message(chat_id, "Приветик! Я - главная цундере. Могу определить, насколько ты подходишь под описание цундере :3", reply_markup = markup)

@bot.callback_query_handler(func = lambda call: True)
def handle_callback(call):
    chat_id = call.message.chat.id
    bot.answer_callback_query(call.id)
    if call.data == "start_quiz":
        user_data[chat_id] = {"state": "in_quiz", "score": 0}
        try:
            bot.delete_message(chat_id, call.message.message_id)
        except telebot.apihelper.ApiTelegramException as e:
            if e.error_code == 400:
                pass
            else:
                raise
        send_question(chat_id, 0)
        return
    if chat_id not in user_data:
        markup = types.InlineKeyboardMarkup()
        btn_restart = types.InlineKeyboardButton(text = "Начать заново", callback_data = "start_quiz")
        markup.add(btn_restart)
        bot.send_message(chat_id, "Упс! Начнем сначала", reply_markup = markup)
        return

    step_from_btn, score_from_btn = call.data.split("_")
    step = int(step_from_btn)
    score = int(score_from_btn)

    try:
        bot.delete_message(chat_id, call.message.message_id)
    except telebot.apihelper.ApiTelegramException as e:
        if e.error_code == 400:
            pass
        else:
            raise

    user_data[chat_id]["score"] += score
    next_step = step + 1

    if next_step == len(questions):
        final_score = user_data[chat_id]["score"]
        percent = int((final_score/max_score)*100)
        result_text = f"Все!\nСледуя базовому геометрическому анализу, ты на {percent}% цундере!"

        if percent >= 85:
            result_text += "\n\nТы теперь официально приглашен в закрытый клуб Цундере!"
        elif percent >=50:
            result_text += "\n\nВ целом норм, +rep"
        elif percent <= 49:
            result_text += "\n\nДурак!"

        markup = types.InlineKeyboardMarkup()
        btn_restart = types.InlineKeyboardButton(text = "Попробовать еще раз", callback_data = "start_quiz")
        markup.add(btn_restart)

        bot.send_message(chat_id, result_text, reply_markup = markup)

        del user_data[chat_id]
    else:
        send_question(chat_id, next_step)

print("Бот с кнопкой старта запущен...")
bot.infinity_polling()







