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

# Adminler
ADMIN_IDS = {8359722718}

# Botun admin olduğu kanallar
KANALLAR = [
    ("Kanal 1", "@kanalusername1"),
    ("Kanal 2", "@kanalusername2"),
    ("Kanal 3", "@kanalusername3"),
]

# Seçilen kanal
selected_channel = {}


# /panel
async def panel(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user_id = update.effective_user.id

    if user_id not in ADMIN_IDS:
        return

    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("📮 Post Paylaş", callback_data="post_paylas")]
    ])

    await update.message.reply_text(
        "🛠 Admin Panel",
        reply_markup=keyboard
    )


# Buton işlemleri
async def callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id

    if user_id not in ADMIN_IDS:
        return

    # Kanal listesi göster
    if query.data == "post_paylas":

        buttons = []

        for kanal_adi, kanal_username in KANALLAR:

            buttons.append([
                InlineKeyboardButton(
                    kanal_adi,
                    callback_data=f"kanalsec|{kanal_username}"
                )
            ])

        keyboard = InlineKeyboardMarkup(buttons)

        await query.message.reply_text(
            "📢 Kanal seç:",
            reply_markup=keyboard
        )

    # Kanal seçildi
    elif query.data.startswith("kanalsec|"):

        kanal = query.data.split("|")[1]

        selected_channel[user_id] = kanal

        await query.message.reply_text(
            f"✅ Seçilen kanal: {kanal}\n\n"
            "Şimdi mesaj / fotoğraf / video gönder."
        )


# Post gönderme sistemi
async def post_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user_id = update.effective_user.id

    if user_id not in ADMIN_IDS:
        return

    if user_id not in selected_channel:
        return

    kanal = selected_channel[user_id]

    try:

        # TEXT
        if update.message.text:

            await context.bot.send_message(
                chat_id=kanal,
                text=update.message.text
            )

        # PHOTO
        elif update.message.photo:

            photo = update.message.photo[-1].file_id

            caption = (
                update.message.caption
                if update.message.caption
                else ""
            )

            await context.bot.send_photo(
                chat_id=kanal,
                photo=photo,
                caption=caption
            )

        # VIDEO
        elif update.message.video:

            video = update.message.video.file_id

            caption = (
                update.message.caption
                if update.message.caption
                else ""
            )

            await context.bot.send_video(
                chat_id=kanal,
                video=video,
                caption=caption
            )

        # DOCUMENT
        elif update.message.document:

            document = update.message.document.file_id

            caption = (
                update.message.caption
                if update.message.caption
                else ""
            )

            await context.bot.send_document(
                chat_id=kanal,
                document=document,
                caption=caption
            )

        await update.message.reply_text(
            "✅ Kanalda paylaşıldı."
        )

    except Exception as e:

        await update.message.reply_text(
            f"❌ Hata:\n{e}"
        )

    del selected_channel[user_id]


# BOT
app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("panel", panel))

app.add_handler(CallbackQueryHandler(callback_handler))

app.add_handler(MessageHandler(
    filters.TEXT |
    filters.PHOTO |
    filters.VIDEO |
    filters.Document.ALL,
    post_handler
))

print("✅ Bot çalışıyor...")
app.run_polling()
