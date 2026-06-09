cat > bot.py << 'EOF'
#!/usr/bin/env python3
import os, json, asyncio, time, random
from datetime import datetime
from collections import defaultdict
from telegram import Update, BotCommand, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes

BOT_TOKEN = "8595735643:AAH1KTUVqrUpQJ_ScZiTBZO0TuwvVXfwBKA"
MASTER_ADMIN_ID = 7976711310

DATA_FILE = "bot_data.json"
def load_data():
    try:
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    except:
        return {"users": {}, "banned_users": [], "game_scores": {},
                "bot_stats": {"total_commands": 0, "total_ai": 0, "total_images": 0, "total_stickers": 0, "start_time": time.time()}}
def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f)
data = load_data()

user_messages = defaultdict(list)

AI_RESPONSES = {
    "hai": "Halo juga! Ada yang bisa saya bantu? 😊",
    "hello": "Hello! Welcome to Super Bot! 🎉",
    "apa kabar": "Baik! Kamu gimana?",
    "siapa kamu": "Aku Super Bot! 🤖",
    "terima kasih": "Sama-sama! ❤️",
    "joke": "Kenapa ayam berkokok? Punya beak! 🐔",
    "quote": "Tetap semangat! 💪",
    "help": "Gunakan /help untuk perintah lengkap."
}

# ========== COMMAND HANDLERS ==========
async def start(update, context):
    user = update.effective_user
    if str(user.id) not in data["users"]:
        data["users"][str(user.id)] = {"name": user.first_name, "joined": str(datetime.now())}
        save_data(data)
    keyboard = [
        [InlineKeyboardButton("🤖 AI Chat", callback_data="ai"),
         InlineKeyboardButton("🎮 Game", callback_data="game")],
        [InlineKeyboardButton("🎨 Stiker", callback_data="sticker"),
         InlineKeyboardButton("🖼️ Gambar", callback_data="image")],
        [InlineKeyboardButton("🌤️ Cuaca", callback_data="weather"),
         InlineKeyboardButton("📰 Berita", callback_data="news")],
        [InlineKeyboardButton("🔍 Google", callback_data="google"),
         InlineKeyboardButton("📚 Wikipedia", callback_data="wiki")],
        [InlineKeyboardButton("🌐 Translate", callback_data="translate"),
         InlineKeyboardButton("📊 Stat", callback_data="stats")]
    ]
    await update.message.reply_text(
        f"Halo {user.first_name}!\nBot siap digunakan.\nGunakan /help untuk semua perintah.",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def help_command(update, context):
    text = """📚 *PERINTAH LENGKAP*

🤖 *AI Chat*
/ai <pesan> - Chat dengan AI (contoh: /ai hai)

🎮 *Game*
/game - Menu game
/guess <angka> - Tebak angka 1-30

🎨 *Stiker*
/sticker <teks> - Buat stiker dari teks
/stickerpic (balas foto) - Buat stiker dari foto

🖼️ *Gambar AI*
/imagine <deskripsi> - Generate gambar (demo)

🌤️ *Cuaca*
/weather <kota> - Info cuaca (demo)

📰 *Berita*
/news - Berita terkini (demo)

🔍 *Pencarian*
/google <query> - Cari di Google
/wikipedia <query> - Cari di Wikipedia

🌐 *Translate*
/translate <teks> - Terjemahkan teks

📊 *Informasi*
/ping - Cek kecepatan bot
/info - Info akun Anda
/stats - Statistik bot
/about - Tentang bot

👑 *Admin (khusus owner)*
/admin - Panel admin
/broadcast <pesan> - Kirim pesan ke semua user
/users - Lihat daftar user

Bot berjalan 24/7 di Kuberns Cloud!"""
    await update.message.reply_text(text, parse_mode="Markdown")

async def ai_chat(update, context):
    if not context.args:
        await update.message.reply_text("Contoh: /ai hai")
        return
    q = " ".join(context.args).lower()
    resp = AI_RESPONSES.get(q, "Menarik! Ceritakan lebih lanjut.")
    data["bot_stats"]["total_ai"] += 1
    save_data(data)
    await update.message.reply_text(f"🤖 {resp}")

async def game_menu(update, context):
    keyboard = [[InlineKeyboardButton("🔢 Tebak Angka", callback_data="guess_game")]]
    await update.message.reply_text("🎮 Pilih game:", reply_markup=InlineKeyboardMarkup(keyboard))

async def guess_game_start(update, context):
    num = random.randint(1, 30)
    context.user_data['guess_num'] = num
    await update.message.reply_text("Tebak angka 1-30!\nKetik /guess <angka>")

async def guess_number(update, context):
    if not context.args or 'guess_num' not in context.user_data: return
    try:
        guess = int(context.args[0])
        target = context.user_data['guess_num']
        if guess == target:
            uid = str(update.effective_user.id)
            data["game_scores"][uid] = data["game_scores"].get(uid, 0) + 10
            save_data(data)
            await update.message.reply_text(f"🎉 Benar! Angkanya {target}. +10 poin!")
            del context.user_data['guess_num']
        else:
            await update.message.reply_text("❌ Salah, coba lagi!")
    except:
        pass

async def create_sticker(update, context):
    if not context.args:
        await update.message.reply_text("Contoh: /sticker Selamat pagi")
        return
    text = " ".join(context.args)
    data["bot_stats"]["total_stickers"] += 1
    save_data(data)
    await update.message.reply_text(f"🎨 Stiker teks: '{text}' (demo)")

async def sticker_from_photo(update, context):
    if not update.message.reply_to_message or not update.message.reply_to_message.photo:
        await update.message.reply_text("Balas foto dengan /stickerpic")
        return
    await update.message.reply_text("🎨 Memproses stiker dari foto... (demo)")
    data["bot_stats"]["total_stickers"] += 1
    save_data(data)

async def imagine(update, context):
    if not context.args:
        await update.message.reply_text("Contoh: /imagine kucing lucu")
        return
    prompt = " ".join(context.args)
    msg = await update.message.reply_text(f"🎨 Membuat gambar: {prompt} ... (demo)")
    await asyncio.sleep(2)
    await msg.edit_text(f"🖼️ Gambar untuk '{prompt}' (demo)\n✨ Untuk gambar asli, gunakan Leonardo.ai atau Bing Image Creator.")
    data["bot_stats"]["total_images"] += 1
    save_data(data)

async def weather(update, context):
    if not context.args:
        await update.message.reply_text("Contoh: /weather Jakarta")
        return
    city = " ".join(context.args)
    temp = random.randint(22, 35)
    cond = random.choice(["Cerah", "Berawan", "Hujan Ringan"])
    await update.message.reply_text(f"🌤️ Cuaca di {city}: {temp}°C, {cond}\n📌 Data simulasi")

async def news(update, context):
    berita = [
        "📰 AI generatif semakin canggih!",
        "📰 Telegram merilis fitur story untuk channel besar",
        "📰 SpaceX sukses luncurkan roket Starship",
        "📰 Indonesia resmi jadi tuan rumah Piala Dunia U-20",
        "📰 Harga crypto Bitcoin tembus $70.000"
    ]
    await update.message.reply_text("📡 *Berita Terkini*\n\n" + "\n".join(berita), parse_mode="Markdown")

async def google_search(update, context):
    if not context.args:
        await update.message.reply_text("Contoh: /google Python tutorial")
        return
    q = " ".join(context.args)
    await update.message.reply_text(f"🔍 *Hasil Google:*\nhttps://www.google.com/search?q={q.replace(' ', '+')}\n\n🔗 Klik link untuk melihat hasil.")

async def wikipedia(update, context):
    if not context.args:
        await update.message.reply_text("Contoh: /wikipedia Jakarta")
        return
    q = " ".join(context.args)
    await update.message.reply_text(f"📚 *Wikipedia:*\nhttps://id.wikipedia.org/wiki/{q.replace(' ', '_')}")

async def translate(update, context):
    if not context.args:
        await update.message.reply_text("Contoh: /translate Hello world")
        return
    text = " ".join(context.args)
    await update.message.reply_text(f"🌐 *Terjemahan (demo):*\n'{text}' → (ke Indonesia)\n\n📌 Gunakan Google Translate untuk akurasi lebih.")

async def ping(update, context):
    start = time.time()
    msg = await update.message.reply_text("🏓 Ping...")
    await msg.edit_text(f"🏓 Pong! `{(time.time()-start)*1000:.0f}ms`", parse_mode="Markdown")

async def info(update, context):
    user = update.effective_user
    is_admin = "✅ Ya" if user.id == MASTER_ADMIN_ID else "❌ Tidak"
    await update.message.reply_text(f"📱 *Info Anda*\nID: `{user.id}`\nAdmin: {is_admin}", parse_mode="Markdown")

async def stats(update, context):
    total_users = len(data["users"])
    ai_queries = data["bot_stats"]["total_ai"]
    images = data["bot_stats"]["total_images"]
    stickers = data["bot_stats"]["total_stickers"]
    await update.message.reply_text(f"📊 *Statistik Bot*\n👤 User: {total_users}\n💬 AI chat: {ai_queries}\n🎨 Gambar: {images}\n🏷️ Stiker: {stickers}", parse_mode="Markdown")

async def about(update, context):
    await update.message.reply_text("🤖 *Super Bot v5.0*\n✨ Fitur: AI, Game, Stiker, Gambar, Cuaca, Berita, Google, Wikipedia, Translate, Admin Panel\n☁️ Hosting: Kuberns Cloud\n🎉 24/7 Online!")

async def admin_panel(update, context):
    if update.effective_user.id != MASTER_ADMIN_ID:
        await update.message.reply_text("⛔ Akses ditolak (hanya owner)")
        return
    keyboard = [
        [InlineKeyboardButton("📢 Broadcast", callback_data="admin_broadcast")],
        [InlineKeyboardButton("👥 Daftar User", callback_data="admin_users")]
    ]
    await update.message.reply_text(f"🔧 *Admin Panel*\n👤 Total user: {len(data['users'])}", reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

async def broadcast(update, context):
    if update.effective_user.id != MASTER_ADMIN_ID:
        return
    if not context.args:
        await update.message.reply_text("📢 Gunakan: /broadcast <pesan>")
        return
    pesan = " ".join(context.args)
    count = 0
    for uid in data["users"]:
        try:
            await context.bot.send_message(chat_id=int(uid), text=f"📢 {pesan}")
            count += 1
            await asyncio.sleep(0.1)
        except:
            pass
    await update.message.reply_text(f"✅ Broadcast terkirim ke {count} user")

async def users_list(update, context):
    if update.effective_user.id != MASTER_ADMIN_ID:
        return
    if not data["users"]:
        await update.message.reply_text("Belum ada pengguna.")
        return
    user_ids = list(data["users"].keys())[:30]
    text = "👥 *Daftar User (30 terakhir):*\n" + "\n".join(user_ids)
    await update.message.reply_text(text, parse_mode="Markdown")

async def anti_spam(update, context):
    if not update.message or not update.message.text: return
    uid = update.effective_user.id
    now = time.time()
    user_messages[uid] = [t for t in user_messages[uid] if now - t < 5]
    user_messages[uid].append(now)
    if len(user_messages[uid]) > 5:
        await update.message.delete()

async def callback(update, context):
    query = update.callback_query
    await query.answer()
    if query.data == "guess_game":
        await guess_game_start(update, context)
        await query.delete_message()
    elif query.data == "admin_broadcast":
        await query.edit_message_text("📢 Gunakan: /broadcast <pesan>")
    elif query.data == "admin_users":
        await users_list(update, context)
        await query.delete_message()
    elif query.data == "ai":
        await query.edit_message_text("Gunakan /ai <pesan>, contoh: /ai hai")
    elif query.data == "game":
        await game_menu(update, context)
        await query.delete_message()
    elif query.data == "sticker":
        await query.edit_message_text("🎨 /sticker <teks> atau /stickerpic (balas foto)")
    elif query.data == "image":
        await query.edit_message_text("🎨 /imagine <deskripsi>\nContoh: /imagine kucing lucu")
    elif query.data == "weather":
        await query.edit_message_text("🌤️ /weather <kota> (demo)")
    elif query.data == "news":
        await news(update, context)
        await query.delete_message()
    elif query.data == "google":
        await query.edit_message_text("🔍 /google <kata kunci>")
    elif query.data == "wiki":
        await query.edit_message_text("📚 /wikipedia <kata kunci>")
    elif query.data == "translate":
        await query.edit_message_text("🌐 /translate <teks>")
    elif query.data == "stats":
        await stats(update, context)
        await query.delete_message()

async def set_commands(app):
    await app.bot.set_my_commands([
        BotCommand("start", "Menu utama"), BotCommand("help", "Semua perintah"),
        BotCommand("ai", "Chat AI"), BotCommand("game", "Game tebak angka"),
        BotCommand("sticker", "Stiker teks"), BotCommand("stickerpic", "Stiker dari foto"),
        BotCommand("imagine", "Generate gambar AI"), BotCommand("weather", "Cuaca"),
        BotCommand("news", "Berita"), BotCommand("google", "Cari Google"),
        BotCommand("wikipedia", "Cari Wikipedia"), BotCommand("translate", "Translate"),
        BotCommand("ping", "Cek ping"), BotCommand("info", "Info akun"),
        BotCommand("stats", "Statistik bot"), BotCommand("about", "Tentang bot"),
        BotCommand("admin", "Admin panel")
    ])

def main():
    print("🚀 Starting Super Telegram Bot (Full Version) for Kuberns...")
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("ai", ai_chat))
    app.add_handler(CommandHandler("game", game_menu))
    app.add_handler(CommandHandler("guess", guess_number))
    app.add_handler(CommandHandler("sticker", create_sticker))
    app.add_handler(CommandHandler("stickerpic", sticker_from_photo))
    app.add_handler(CommandHandler("imagine", imagine))
    app.add_handler(CommandHandler("weather", weather))
    app.add_handler(CommandHandler("news", news))
    app.add_handler(CommandHandler("google", google_search))
    app.add_handler(CommandHandler("wikipedia", wikipedia))
    app.add_handler(CommandHandler("translate", translate))
    app.add_handler(CommandHandler("ping", ping))
    app.add_handler(CommandHandler("info", info))
    app.add_handler(CommandHandler("stats", stats))
    app.add_handler(CommandHandler("about", about))
    app.add_handler(CommandHandler("admin", admin_panel))
    app.add_handler(CommandHandler("broadcast", broadcast))
    app.add_handler(CommandHandler("users", users_list))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, anti_spam))
    app.add_handler(CallbackQueryHandler(callback))
    asyncio.run(set_commands(app))
    print("✅ Bot is running 24/7! Press Ctrl+C to stop.")
    app.run_polling()

if __name__ == "__main__":
    main()
EOF
