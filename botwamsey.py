import json
import logging
from telegram import Update, KeyboardButton, ReplyKeyboardMarkup, InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

# ==================== SOZLAMALAR ====================
BOT_TOKEN = "8764569815:AAETdYXacrrjuwIOTXbOxboGtrcXRDWfrXU"
WEB_APP_URL = "https://wamseybukhara.netlify.app/"  # Web App (Sayt) havolasi
LINK_URL = "https://t.me/wamsey_shopping_bot"  # Ulanadigan bot havolasi

# O'zingizning shaxsiy Telegram ID'ingizni shu yerga yozing
ADMIN_ID = 7774183081

# Logo rasmi
LOGO_URL = "https://scontent.cdninstagram.com/v/t51.2885-19/385201321_346464567953051_2161616833511782693_n.jpg?stp=dst-jpg_s150x150_tt6&_nc_cat=102&ccb=7-5&_nc_sid=f7ccc5&efg=eyJ2ZW5jb2RlX3RhZyI6InByb2ZpbGVfcGljLnd3dy4xMDcxLkMzIn0%3D&_nc_ohc=B6gM6Jdf5kYQ7kNvwEocy16&_nc_oc=Adoyy1hiwTIWD8oBnEWYhJPCGaQjMbQSCjrUC12V0NRSxRZd0Sd8AzpzIPkygy0au54&_nc_zt=24&_nc_ht=scontent.cdninstagram.com&_nc_ss=7ba8c&oh=00_AQC7vi4aahv7PJEmr3pW437lHcBQHAV5RCNa8c7hkyPEkA&oe=6A6D0612"

# ==================== STATISTIKA MA'LUMOTLARI ====================
users_db = set()  # Botdan foydalanganlar ro'yxati (ID)
total_orders = 0  # Saytdan tushgan buyurtmalar soni
contact_clicks = 0  # Bog'lanish botiga o'tganlar soni

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)


# ==================== /START BUYRUG'I ====================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    first_name = user.first_name

    # Yangi foydalanuvchini bazaga qo'shish
    users_db.add(user.id)

    # Salomlashuv matni
    welcome_text = (
        f"Assalomu alaykum, hurmatli <b>{first_name}</b>! 👋\n\n"
        f"<b>WAMSEY</b> premium erkaklar kiyimi do'konining rasmiy botiga xush kelibsiz! ✨\n\n"
        f"Siz bu yerda Yevropa va Italiyaning eng so'nggi va zamonaviy urfdagi kiyim-kechaklarini xarid qilishingiz mumkin.\n\n"
        f"👇 Boshlash uchun pastdagi tugmalardan birini bosing:"
    )

    # Pastdagi 2 ta tugma
    keyboard = [
        [KeyboardButton(text="🛍 Do'konni Ochish", web_app=WebAppInfo(url=WEB_APP_URL))],
        [KeyboardButton(text="📞 Bog'lanish")]
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

    # Rasm va matnni yuborish
    try:
        await update.message.reply_photo(
            photo=LOGO_URL,
            caption=welcome_text,
            parse_mode="HTML",
            reply_markup=reply_markup
        )
    except Exception as e:
        print(f"Rasm yuklashda xatolik: {e}")
        await update.message.reply_text(
            text=welcome_text,
            parse_mode="HTML",
            reply_markup=reply_markup
        )


# ==================== /ADMIN STATISTIKA PANELI ====================
async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    # Faqat admin kirishi uchun tekshiruv
    if user_id != ADMIN_ID:
        await update.message.reply_text("❌ Siz ushbu botning admini emassiz!")
        return

    stats_text = (
        f"📊 <b>WAMSEY BOT & SAYT STATISTIKASI</b>\n\n"
        f"👥 <b>Umumiy foydalanuvchilar:</b> {len(users_db)} ta\n"
        f"🛒 <b>Saytdan tushgan buyurtmalar:</b> {total_orders} ta\n"
        f"📩 <b>Online Botga o'tganlar:</b> {contact_clicks} marta\n\n"
        f"🟢 <b>Tizim holati:</b> Barcha bot va sayt faol"
    )

    await update.message.reply_text(text=stats_text, parse_mode="HTML")


# ==================== BOG'LANISH TUGMASI BOSILGANDA ====================
async def handle_text_messages(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global contact_clicks
    text = update.message.text
    user = update.effective_user
    users_db.add(user.id)

    if text == "📞 Bog'lanish":
        contact_clicks += 1  # Boshqa botga o'tishlar sonini oshiramiz
        inline_keyboard = [
            [InlineKeyboardButton(text="Online Bot tizimiga utish ", url=LINK_URL)]
        ]
        inline_markup = InlineKeyboardMarkup(inline_keyboard)
        await update.message.reply_text(
            text="Biz bilan siz 'WAMSEY' ning online botiga tashrif buyurasz",
            reply_markup=inline_markup
        )


# ==================== WEB APP BUYURTMA QABUL QILISH ====================
async def handle_web_app_data(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global total_orders
    try:
        raw_data = update.message.web_app_data.data
        data = json.loads(raw_data)

        user = update.effective_user
        users_db.add(user.id)
        total_orders += 1  # Buyurtmalar sonini oshiramiz

        username = f"@{user.username}" if user.username else "Mavjud emas"

        # 1. ADMINGA BORADIGAN BUYURTMA XABARI
        admin_message = (
            f"🛍 <b>WAMSEY YANGI BUYURTMA</b>\n\n"
            f"👤 <b>Ism:</b> {data.get('name', 'Ko\'rsatilmagan')}\n"
            f"📞 <b>Tel:</b> {data.get('phone', 'Ko\'rsatilmagan')}\n"
            f"📍 <b>Manzil:</b> {data.get('address', 'Ko\'rsatilmagan')}\n"
            f"💬 <b>Izoh:</b> {data.get('note', 'Yo\'q')}\n"
            f"🚀 <b>Telegram Profil:</b> {username}\n\n"
            f"📦 <b>MAHSULOTLAR:</b>\n\n"
            f"{data.get('formattedText', '')}"
            f"💰 <b>Subtotal:</b> {data.get('subtotal', 0):,} so'm\n"
            f"💰 <b>JAMI TO'LOV:</b> {data.get('total', 0):,} so'm".replace(",", " ")
        )

        # 2. MIJOZGA BORADIGAN TASDIQ CHEKI
        user_summary_items = ""
        for idx, item in enumerate(data.get('cart', []), start=1):
            item_total = item.get('price', 0) * item.get('qty', 1)
            user_summary_items += f"{idx}. {item.get('name', '')} ({item.get('qty', 1)} ta) — {item_total:,} so'm\n".replace(
                ",", " ")

        client_message = (
            f"✅ <b>Xaridingiz uchun rahmat, {data.get('name', '')}!</b>\n"
            f"Buyurtmangiz muvaffaqiyatli qabul qilindi. Tez orada operatorimiz siz bilan bog'lanadi.\n\n"
            f"📋 <b>BUYURTMA TAFSILOTLARI:</b>\n\n"
            f"{user_summary_items}\n"
            f"💰 <b>Jami to'lov:</b> {data.get('total', 0):,} so'm\n"
            f"📍 <b>Yetkazib berish manzili:</b> {data.get('address', '')}".replace(",", " ")
        )

        await context.bot.send_message(chat_id=ADMIN_ID, text=admin_message, parse_mode="HTML")
        await update.message.reply_text(text=client_message, parse_mode="HTML")

    except Exception as e:
        print(f"Buyurtmani qayta ishlashda xatolik: {e}")


# ==================== BOTNI ISHGA TUSHIRISH ====================
if __name__ == '__main__':
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("admin", admin_panel))  # /admin buyrug'i
    app.add_handler(MessageHandler(filters.StatusUpdate.WEB_APP_DATA, handle_web_app_data))
    app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_text_messages))

    print("Bot muvaffaqiyatli ishga tushdi...")
    app.run_polling()