from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters
)

TOKEN = "8667244213:AAFX56bCsdPvXrsXt7vDgfwQhSRv9x5g1Bk"
ADMIN_IDS = {8359722718}

# BOTUN ADMIN OLDUĞU KANALLAR (AUTO KAYIT)
KANALLAR = set()

selected_channel = {}


# PANEL
async def panel(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if update.effective_user.id not in ADMIN_IDS:
        return

    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("📮 Post Paylaş", callback_data="post_paylas")]
    ])

    await update.message.reply_text("🛠 Admin Panel", reply_markup=keyboard)


# BOTU KANALA EKLEYİNCE /register CHANNEL
async def register(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if update.effective_user.id not in ADMIN_IDS:
        return

    if not context.args:
        await update.message.reply_text("Kullanım: /register @kanal")
        return

    kanal = context.args[0]
    KANALLAR.add(kanal)

    await update.message.reply_text(f"✅ Kanal eklendi: {kanal}")


# CALLBACK
async def callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id

    if user_id not in ADMIN_IDS:
        return

    # POST PAYLAS
    if query.data == "post_paylas":

        if not KANALLAR:
            await query.message.reply_text("❌ Hiç kayıtlı kanal yok.")
            return

        buttons = []

        for kanal in KANALLAR:

            buttons.append([
                InlineKeyboardButton(
                    kanal,
                    callback_data=f"kanal|{kanal}"
                )
            ])

        await query.message.reply_text(
            "📢 Kanal seç:",
            reply_markup=InlineKeyboardMarkup(buttons)
        )

    # KANAL SEÇ
    elif query.data.startswith("kanal|"):

        kanal = query.data.split("|")[1]
        selected_channel[user_id] = kanal

        await query.message.reply_text(
            f"✅ Seçildi: {kanal}\nŞimdi post gönder."
        )


# POST GÖNDER
async def post_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user_id = update.effective_user.id

    if user_id not in ADMIN_IDS:
        return

    if user_id not in selected_channel:
        return

    kanal = selected_channel[user_id]

    try:

        if update.message.text:

            await context.bot.send_message(kanal, update.message.text)

        elif update.message.photo:

            await context.bot.send_photo(
                kanal,
                update.message.photo[-1].file_id,
                caption=update.message.caption
            )

        elif update.message.video:

            await context.bot.send_video(
                kanal,
                update.message.video.file_id,
                caption=update.message.caption
            )

        await update.message.reply_text("✅ Gönderildi")

    except Exception as e:
        await update.message.reply_text(f"❌ Hata: {e}")

    del selected_channel[user_id]


# BOT
app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("panel", panel))
app.add_handler(CommandHandler("register", register))

app.add_handler(CallbackQueryHandler(callback_handler))

app.add_handler(MessageHandler(
    filters.TEXT | filters.PHOTO | filters.VIDEO,
    post_handler
))

print("Bot çalışıyor...")
app.run_polling()
