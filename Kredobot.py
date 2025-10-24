import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters
)

# Fa媒l bukjasy
if not os.path.exists("vpn_files"):
    os.makedirs("vpn_files")

TOKEN = "7750967351:AAGrFHg5XqRn0_rRqjuDRVLx17mQ6uXK9qk"
adminler = {8089459572}

kanallar = []         # Adaty agza bolmaly kanallar
optional_kanallar = []  # go艧ulmasa-da bolar kanallar
gizlin_kanallar = []  # Gizlin g枚rn眉艧de barlanmaly kanallar
menu_yazgy = "馃憢 Kanallara go艧uly艌 we VPN kody aly艌:"
vpn_kody = "馃煝 T盲ze VPN: DARKTUNNEL-123456"
vpn_fa媒l_媒oly = "vpn.ovpn"
banlananlar = []
ulanyjylar = set()

# /start komandasy
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    ulanyjylar.add(user_id)

    if user_id in banlananlar:
        await update.message.reply_text("馃毇 Siz banlandy艌yz.")
        return

    kanal_buttons = []
    row = []

    # Go艧ulmaly kanallar
    for i, (name, url) in enumerate(kanallar, 1):
        row.append(InlineKeyboardButton(name, url=url))
        if i % 2 == 0:
            kanal_buttons.append(row)
            row = []

    if row:
        kanal_buttons.append(row)

    # Optional kanallary menu d眉wmesine go艧mak
    if optional_kanallar:
        # kanal_buttons.append([InlineKeyboardButton("馃敼 Optional Kanallar:", callback_data="optional_kanal_info")])
        for name, url in optional_kanallar:
            kanal_buttons.append([InlineKeyboardButton(name, url=url)])

    kanal_buttons.append([InlineKeyboardButton("鉁� Kody aly艌", callback_data="kody_al")])
    keyboard = InlineKeyboardMarkup(kanal_buttons)

    await update.message.reply_text(menu_yazgy, reply_markup=keyboard)

# Callback d眉wmeleri
async def callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id

    if query.data == "kody_al":
        if user_id in banlananlar:
            await query.message.reply_text("馃毇 Siz banlandy艌yz.")
            return

        not_joined = []
        for name, url in kanallar + gizlin_kanallar:  # Iki sanawy bile barla媒arys
            kanal_username = url.split("/")[-1]
            try:
                member = await context.bot.get_chat_member(chat_id=f"@{kanal_username}", user_id=user_id)
                if member.status in ["left", "kicked"]:
                    not_joined.append(name)
            except:
                not_joined.append(name)

        if not_joined:
            await query.message.reply_text(
                "馃摏 Siz a艧akdaky kanallara go艧ulmadyk:\n" +
                "\n".join(f"鈥� {n}" for n in not_joined)
            )
            return

        # Eger hemmesine go艧ulan bolsa, VPN kod we fa媒l iberil媒盲r:
        await query.message.reply_text(vpn_kody)

        try:
            with open(vpn_fa媒l_媒oly, "rb") as file:
                await context.bot.send_document(chat_id=user_id, document=file, filename=os.path.basename(vpn_fa媒l_媒oly))
        except FileNotFoundError:
            await query.message.reply_text("Sizi艌 Kodu艌yz 馃憜馃徎馃憜馃徎.")

    elif query.data == "panel":
        if user_id not in adminler:
            await query.message.reply_text("鉂� Bu di艌e admin 眉莽in.")
            return
        await show_panel(update, context)

    elif query.data == "banla":
        context.user_data["banla"] = True
        await query.message.reply_text("Ulanyjy ID girizi艌 (banlamak 眉莽in):")

    elif query.data == "ban_ac":
        context.user_data["ban_ac"] = True
        await query.message.reply_text("ID girizi艌 (ban a莽mak 眉莽in):")

    elif query.data == "vpn_uytget":
        context.user_data["vpn_text_only"] = True
        await query.message.reply_text("T盲ze VPN koduny girizi艌 (di艌e tekst):")

    elif query.data == "vpn_text_only":
        context.user_data["vpn_text_only"] = True
        await query.message.reply_text("T盲ze VPN koduny girizi艌 (di艌e tekst):")

    elif query.data == "bildiris":
        context.user_data["bildiris"] = True
        await query.message.reply_text("Bildiri艧i girizi艌:")

    elif query.data == "kanal_gos":
        context.user_data["kanal_gos"] = True
        await query.message.reply_text("Kanal ady we URL girizi艌. Mysal: Kanal Ady | https://t.me/kanal")

    elif query.data == "kanal_ayyr":
        if not kanallar:
            await query.message.reply_text("馃摥 Kanal 媒ok.")
        else:
            kanal_list = "\n".join(f"{i+1}. {ad}" for i, (ad, _) in enumerate(kanallar))
            await query.message.reply_text(f"A媒yrmak isle媒盲n kanaly艌yzy艌 belgisi:\n{kanal_list}")
            context.user_data["kanal_ayyr"] = True

    elif query.data == "gizlin_kanal_gos":
        context.user_data["gizlin_kanal_gos"] = True
        await query.message.reply_text("Gizlin kanal ady we URL girizi艌. Mysal: Ady | https://t.me/kanal")

    elif query.data == "gizlin_kanal_ayyr":
        if not gizlin_kanallar:
            await query.message.reply_text("馃摥 Gizlin kanal 媒ok.")
        else:
            sanaw = "\n".join(f"{i+1}. {ad}" for i, (ad, _) in enumerate(gizlin_kanallar))
            await query.message.reply_text(f"A媒yrmak isle媒盲n gizlin kanaly艌yzy艌 belgisi:\n{sanaw}")
            context.user_data["gizlin_kanal_ayyr"] = True

    elif query.data == "optional_kanal_gos":
        context.user_data["optional_kanal_gos"] = True
        await query.message.reply_text("Optional kanal ady we URL girizi艌. Mysal: Ady | https://t.me/kanal")

    elif query.data == "optional_kanal_ayyr":
        if not optional_kanallar:
            await query.message.reply_text("馃摥 Optional kanal 媒ok.")
        else:
            sanaw = "\n".join(f"{i+1}. {ad}" for i, (ad, _) in enumerate(optional_kanallar))
            await query.message.reply_text(f"A媒yrmak isle媒盲n optional kanaly艌yzy艌 belgisi:\n{sanaw}")
            context.user_data["optional_kanal_ayyr"] = True

    elif query.data == "optional_kanal_info":
        if optional_kanallar:
            sanaw = "\n".join(f"鈥� {ad}" for ad, _ in optional_kanallar)
            await query.message.reply_text(f"馃敼 Optional Kanallar:\n{sanaw}")
        else:
            await query.message.reply_text("馃摥 Optional kanal 媒ok.")

    elif query.data == "admin_gos":
        context.user_data["admin_gos"] = True
        await query.message.reply_text("T盲ze admin ID girizi艌:")

    # Admin A媒yrmak
    elif query.data == "admin_ayyr":
        if len(adminler) <= 1:
            await query.message.reply_text("鈿狅笍 Di艌e bir admin bar.")
            return

        admin_list = ""
        for aid in adminler:
            try:
                user = await context.bot.get_chat(aid)
                username = user.username or user.first_name or "馃懁 (no name)"
                admin_list += f"{aid} @{username}\n"
            except:
                admin_list += f"{aid} 鉂� Ulanyjy tapylmady\n"

        await query.message.reply_text(f"A媒yrmak isle媒盲n admini艌 ID-si:\n{admin_list}")
        context.user_data["admin_ayyr"] = True

    elif query.data == "menu_uytget":
        context.user_data["menu_uytget"] = True
        await query.message.reply_text("T盲ze men媒u 媒azgysyny girizi艌:")

    elif query.data == "statistika":
        if user_id not in adminler:
            await query.message.reply_text("鉂� Bu di艌e admin 眉莽in.")
            return

        total_users = len(ulanyjylar)
        total_banned = len(banlananlar)
        total_admins = len(adminler)
        total_channels = len(kanallar)
        total_optional = len(optional_kanallar)
        total_hidden = len(gizlin_kanallar)

        stats_text = (
    "馃搳 *Bot Statistikalary:*\n\n"
    f"馃懃 Ulanyjylar: *{total_users}*\n"
    f"馃毇 Banlananlar: *{total_banned}*\n"
    f"馃懁 Adminler: *{total_admins}*\n"
    f"馃摙 Kanallar: *{total_channels}*\n"
    f"馃暤锔忊�嶁檪锔� Gizlin: *{total_hidden}*\n"
    f"馃敼 Optional: *{total_optional}*"
)

        await query.message.reply_text(stats_text, parse_mode="Markdown")

# Admin panel
async def show_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    admin_keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("馃毇 Ban ulanyjy", callback_data="banla")],
        [InlineKeyboardButton("鈾伙笍 Ban a莽", callback_data="ban_ac")],
        [InlineKeyboardButton("馃攣 VPN kod 眉媒tget", callback_data="vpn_uytget")],
        [InlineKeyboardButton("馃摙 Bildiri艧 ugrat", callback_data="bildiris")],
        [InlineKeyboardButton("鉃� Kanal Go艧", callback_data="kanal_gos")],
        [InlineKeyboardButton("鉃� Kanal A媒yr", callback_data="kanal_ayyr")],
        [InlineKeyboardButton("馃暤锔忊�嶁檪锔忊灂 Gizlin Kanal Go艧", callback_data="gizlin_kanal_gos")],
        [InlineKeyboardButton("馃暤锔忊�嶁檪锔忊灃 Gizlin Kanal A媒yr", callback_data="gizlin_kanal_ayyr")],
        [InlineKeyboardButton("鉃� Optional Kanal Go艧", callback_data="optional_kanal_gos")],
        [InlineKeyboardButton("鉃� Optional Kanal A媒yr", callback_data="optional_kanal_ayyr")],
        [InlineKeyboardButton("馃懁鉃� Admin Go艧", callback_data="admin_gos")],
        [InlineKeyboardButton("馃懁鉃� Admin A媒yr", callback_data="admin_ayyr")],
        [InlineKeyboardButton("馃摑 Men媒u 脺媒tget", callback_data="menu_uytget")],
        [InlineKeyboardButton("馃搳 Statistika", callback_data="statistika")]
    ])
    await update.message.reply_text("馃洜 Admin panel:", reply_markup=admin_keyboard)

async def panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in adminler:
        return
    await show_panel(update, context)

# Message handler
async def mesaj_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = update.message.text if update.message.text else ""

    if context.user_data.get("banla"):
        try:
            banlananlar.append(int(text))
            await update.message.reply_text("鉁� Banlandy.")
        except:
            await update.message.reply_text("鉂� N盲dogry ID")
        del context.user_data["banla"]

    elif context.user_data.get("ban_ac"):
        try:
            banlananlar.remove(int(text))
            await update.message.reply_text("鉁� Ban a莽yldy.")
        except:
            await update.message.reply_text("鉂� ID tapylmady")
        del context.user_data["ban_ac"]

    elif context.user_data.get("vpn_text_only"):
        global vpn_kody
        vpn_kody = text
        await update.message.reply_text(f"鉁� T盲ze VPN kody 媒atda saklandy:\n```\n{vpn_kody}\n```", parse_mode="Markdown")
        del context.user_data["vpn_text_only"]

    elif context.user_data.get("bildiris"):
        for uid in ulanyjylar:
            try:
                await context.bot.send_message(chat_id=uid, text=f"馃摙 Bildiri艧:\n\n{text}")
            except:
                pass
        await update.message.reply_text(f"鉁� Bildiri艧 ugradyldy:\n```\n{text}\n```", parse_mode="Markdown")
        del context.user_data["bildiris"]

    elif context.user_data.get("kanal_gos"):
        try:
            ad, url = map(str.strip, text.split("|"))
            if not url.startswith("https://t.me/"):
                raise ValueError
            kanallar.append((ad, url))
            await update.message.reply_text("鉁� Kanal go艧uldy")
        except:
            await update.message.reply_text("鉂� Format 媒al艌y艧. Mysal: Ady | https://t.me/kanal")
        del context.user_data["kanal_gos"]

    elif context.user_data.get("kanal_ayyr"):
        try:
            indeks = int(text) - 1
            pozuldy = kanallar.pop(indeks)
            await update.message.reply_text(f"鉂� Kanal a媒ryldy: {pozuldy[0]}")
        except:
            await update.message.reply_text("鉂� N盲dogry belgi")
        del context.user_data["kanal_ayyr"]

    elif context.user_data.get("gizlin_kanal_gos"):
        try:
            ad, url = map(str.strip, text.split("|"))
            if not url.startswith("https://t.me/"):
                raise ValueError
            gizlin_kanallar.append((ad, url))
            await update.message.reply_text("鉁� Gizlin kanal go艧uldy")
        except:
            await update.message.reply_text("鉂� Format 媒al艌y艧. Mysal: Ady | https://t.me/kanal")
        del context.user_data["gizlin_kanal_gos"]
        user_data["gizlin_kanal_gos"]

    elif context.user_data.get("gizlin_kanal_ayyr"):
        try:
            indeks = int(text) - 1
            pozuldy = gizlin_kanallar.pop(indeks)
            await update.message.reply_text(f"鉂� Gizlin kanal a媒ryldy: {pozuldy[0]}")
        except:
            await update.message.reply_text("鉂� N盲dogry belgi")
        del context.user_data["gizlin_kanal_ayyr"]

    elif context.user_data.get("optional_kanal_gos"):
        try:
            ad, url = map(str.strip, text.split("|"))
            if not url.startswith("https://t.me/"):
                raise ValueError
            optional_kanallar.append((ad, url))
            await update.message.reply_text("鉁� Optional kanal go艧uldy")
        except:
            await update.message.reply_text("鉂� Format 媒al艌y艧. Mysal: Ady | https://t.me/kanal")
        del context.user_data["optional_kanal_gos"]
    
    elif context.user_data.get("optional_kanal_ayyr"):
        try:
            indeks = int(text) - 1
            pozuldy = optional_kanallar.pop(indeks)
            await update.message.reply_text(f"鉂� Optional kanal a媒ryldy: {pozuldy[0]}")
        except:
            await update.message.reply_text("鉂� N盲dogry belgi")
        del context.user_data["optional_kanal_ayyr"]

    elif context.user_data.get("menu_uytget"):
        global menu_yazgy
        menu_yazgy = text
        await update.message.reply_text(f"鉁� T盲ze men媒u 媒azgy:\n```\n{menu_yazgy}\n```", parse_mode="Markdown")
        del context.user_data["menu_uytget"]

# Boty ba艧lat
app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("panel", panel))
app.add_handler(CallbackQueryHandler(callback_handler))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, mesaj_handler))
app.add_handler(MessageHandler(filters.Document.ALL, mesaj_handler))

print("鉁� Bot ba艧lady!")
app.run_polling()