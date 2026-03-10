import telebot
from telebot import types

TOKEN = '8243664894:AAFycjnkl07x9V3w92mOH9ZSbNAPAfvmMl8'
bot = telebot.TeleBot(TOKEN)

KANAL = '@yopiqtest'
ADMIN_ID = 6911677186

pending_payments = {}

@bot.message_handler(commands=['start'])
def start(message):
    user_id = message.from_user.id

    markup = types.InlineKeyboardMarkup()

    btn_subscribe = types.InlineKeyboardButton(
        text="Kanalga obuna bo‘lish",
        url=f"https://t.me/{KANAL[1:]}"
    )

    btn_check = types.InlineKeyboardButton(
        text="Obuna bo‘ldim",
        callback_data="check_subscribe"
    )

    markup.add(btn_subscribe, btn_check)

    bot.send_message(
        user_id,
        "Hush kelibsiz! Kanalga obuna bo‘ling.",
        reply_markup=markup
    )


@bot.callback_query_handler(func=lambda call: call.data == "check_subscribe")
def check_subscribe(call):

    user_id = call.from_user.id

    try:

        member = bot.get_chat_member(KANAL, user_id)

        if member.status != "left":

            bot.answer_callback_query(call.id, "Obuna tasdiqlandi ✅")

            show_main_menu(user_id)

        else:

            bot.answer_callback_query(call.id, "Avval kanalga obuna bo‘ling ❌")

    except:

        bot.send_message(user_id, "Xatolik yuz berdi")


def show_main_menu(user_id):

    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)

    btn = types.KeyboardButton("Kanalga to‘lov qilish")

    markup.add(btn)

    bot.send_message(user_id, "Asosiy menyu", reply_markup=markup)


@bot.message_handler(func=lambda message: message.text == "Kanalga to‘lov qilish")
def payment_process(message):

    bot.send_message(
        message.chat.id,
        "To‘lovni ushbu karta raqamiga qiling:\n\n"
        "1234 5678 9012 3456\n\n"
        "To‘lovdan keyin chek yuboring."
    )


@bot.message_handler(content_types=['photo'])
def receive_check(message):

    user_id = message.from_user.id

    file_id = message.photo[-1].file_id

    pending_payments[user_id] = True

    markup = types.InlineKeyboardMarkup()

    btn_accept = types.InlineKeyboardButton(
        "✅ Tasdiqlash",
        callback_data=f"accept_{user_id}"
    )

    btn_reject = types.InlineKeyboardButton(
        "❌ Tasdiqlamaslik",
        callback_data=f"reject_{user_id}"
    )

    markup.add(btn_accept, btn_reject)

    bot.send_message(
        message.chat.id,
        "Chek adminga yuborildi."
    )

    bot.send_photo(
        ADMIN_ID,
        file_id,
        caption=f"Yangi to‘lov\nUser ID: {user_id}",
        reply_markup=markup
    )


@bot.callback_query_handler(func=lambda call: call.data.startswith("accept_"))
def accept_payment(call):

    user_id = int(call.data.split("_")[1])

    if user_id in pending_payments:

        bot.send_message(
            user_id,
            f"✅ To‘lovingiz tasdiqlandi\n\nKanal ssilka:\nhttps://t.me/{KANAL[1:]}"
        )

        del pending_payments[user_id]

        bot.answer_callback_query(call.id, "Tasdiqlandi")


@bot.callback_query_handler(func=lambda call: call.data.startswith("reject_"))
def reject_payment(call):

    user_id = int(call.data.split("_")[1])

    if user_id in pending_payments:

        bot.send_message(
            user_id,
            "❌ To‘lovingiz tasdiqlanmadi."
        )

        del pending_payments[user_id]

        bot.answer_callback_query(call.id, "Rad etildi")


bot.infinity_polling()
