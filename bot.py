import asyncio
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)
from config import TELEGRAM_TOKEN, KLING_ACCESS_KEY, KLING_SECRET_KEY, PORT, WEBHOOK_URL
from kling_api import create_video_from_image, check_video_status

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# State sementara per user (in-memory, cukup untuk Railway single instance)
user_sessions: dict = {}

MOTION_OPTIONS = {
    "general":   "🎬 General (Auto)",
    "zoom_in":   "🔍 Zoom In",
    "zoom_out":  "🔎 Zoom Out",
    "pan_left":  "⬅️ Pan Left",
    "pan_right": "➡️ Pan Right",
    "tilt_up":   "⬆️ Tilt Up",
    "tilt_down": "⬇️ Tilt Down",
    "rotate":    "🔄 Rotate",
}

DURATION_OPTIONS = {"5": "⏱ 5 detik", "10": "⏱ 10 detik"}


# ───────────────────────── HANDLERS ─────────────────────────

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 *Selamat datang di Kling AI Motion Bot!*\n\n"
        "📸 Kirimkan sebuah *foto/gambar* ke saya.\n"
        "Saya akan mengubahnya menjadi *video bergerak* dengan motion control pilihan Anda!\n\n"
        "Perintah:\n"
        "/start — Tampilkan pesan ini\n"
        "/help  — Panduan penggunaan",
        parse_mode="Markdown",
    )


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📖 *Cara Pakai Bot ini:*\n\n"
        "1️⃣ Kirim gambar ke bot\n"
        "2️⃣ Pilih *durasi* video (5 atau 10 detik)\n"
        "3️⃣ Pilih *motion control* kamera\n"
        "4️⃣ Tunggu 1–3 menit\n"
        "5️⃣ Video siap diterima! 🎉\n\n"
        "🎥 *Pilihan Motion:*\n"
        "• General — gerakan otomatis\n"
        "• Zoom In / Zoom Out\n"
        "• Pan Left / Pan Right\n"
        "• Tilt Up / Tilt Down\n"
        "• Rotate",
        parse_mode="Markdown",
    )


async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    photo = update.message.photo[-1]
    file = await context.bot.get_file(photo.file_id)

    # Simpan URL gambar ke sesi user
    user_sessions[user_id] = {"image_url": file.file_path}

    # Tanya durasi dulu
    keyboard = [
        [InlineKeyboardButton(label, callback_data=f"dur_{key}")]
        for key, label in DURATION_OPTIONS.items()
    ]
    await update.message.reply_text(
        "✅ *Gambar diterima!*\n\nPilih *durasi* video:",
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown",
    )


async def handle_duration_choice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id

    if user_id not in user_sessions:
        await query.edit_message_text("❌ Sesi habis. Kirim ulang gambar Anda.")
        return

    duration = query.data.replace("dur_", "")
    user_sessions[user_id]["duration"] = int(duration)

    # Tampilkan pilihan motion (2 kolom)
    motion_items = list(MOTION_OPTIONS.items())
    keyboard = [
        [
            InlineKeyboardButton(motion_items[i][1], callback_data=f"mot_{motion_items[i][0]}"),
            InlineKeyboardButton(motion_items[i + 1][1], callback_data=f"mot_{motion_items[i + 1][0]}"),
        ]
        for i in range(0, len(motion_items) - 1, 2)
    ]
    # Tambah sisa jika ganjil
    if len(motion_items) % 2 != 0:
        last = motion_items[-1]
        keyboard.append([InlineKeyboardButton(last[1], callback_data=f"mot_{last[0]}")])

    await query.edit_message_text(
        f"⏱ Durasi: *{duration} detik*\n\nPilih *motion control* kamera:",
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown",
    )


async def handle_motion_choice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id

    if user_id not in user_sessions:
        await query.edit_message_text("❌ Sesi habis. Kirim ulang gambar Anda.")
        return

    motion_type = query.data.replace("mot_", "")
    session = user_sessions[user_id]
    image_url = session["image_url"]
    duration = session.get("duration", 5)
    motion_label = MOTION_OPTIONS.get(motion_type, motion_type)

    await query.edit_message_text(
        f"⏳ *Memproses video...*\n\n"
        f"🎥 Motion: {motion_label}\n"
        f"⏱ Durasi: {duration} detik\n\n"
        f"Mohon tunggu 1–3 menit ☕",
        parse_mode="Markdown",
    )

    try:
        result = create_video_from_image(
            access_key=KLING_ACCESS_KEY,
            secret_key=KLING_SECRET_KEY,
            image_url=image_url,
            prompt="Animate this image with smooth, natural motion",
            motion_type=motion_type,
            duration=duration,
        )
    except Exception as e:
        logger.error(f"Kling API error: {e}")
        await context.bot.send_message(
            chat_id=query.message.chat_id,
            text=f"❌ Gagal menghubungi Kling AI. Coba lagi nanti.\n`{e}`",
            parse_mode="Markdown",
        )
        return

    task_id = result.get("data", {}).get("task_id")
    if not task_id:
        await context.bot.send_message(
            chat_id=query.message.chat_id,
            text=f"❌ Gagal membuat task.\nRespon API: `{result}`",
            parse_mode="Markdown",
        )
        return

    logger.info(f"Task created: {task_id} for user {user_id}")

    # Polling sampai selesai (max 5 menit)
    for attempt in range(30):
        await asyncio.sleep(10)
        try:
            status_data = check_video_status(KLING_ACCESS_KEY, KLING_SECRET_KEY, task_id)
        except Exception as e:
            logger.warning(f"Polling error attempt {attempt}: {e}")
            continue

        status = status_data.get("data", {}).get("task_status", "")
        logger.info(f"Task {task_id} status: {status} (attempt {attempt+1})")

        if status == "succeed":
            try:
                video_url = status_data["data"]["task_result"]["videos"][0]["url"]
            except (KeyError, IndexError):
                await context.bot.send_message(
                    chat_id=query.message.chat_id,
                    text="❌ Video selesai tapi URL tidak ditemukan.",
                )
                return

            await context.bot.send_video(
                chat_id=query.message.chat_id,
                video=video_url,
                caption=(
                    f"✅ *Video selesai!*\n"
                    f"🎥 Motion: {motion_label}\n"
                    f"⏱ Durasi: {duration} detik\n\n"
                    f"Kirim gambar lain untuk membuat video baru!"
                ),
                parse_mode="Markdown",
            )
            # Bersihkan sesi
            user_sessions.pop(user_id, None)
            return

        elif status == "failed":
            err_msg = status_data.get("data", {}).get("task_status_msg", "Unknown error")
            await context.bot.send_message(
                chat_id=query.message.chat_id,
                text=f"❌ *Gagal generate video.*\nAlasan: `{err_msg}`\n\nSilakan coba lagi.",
                parse_mode="Markdown",
            )
            user_sessions.pop(user_id, None)
            return

    # Timeout
    await context.bot.send_message(
        chat_id=query.message.chat_id,
        text=(
            "⏰ *Timeout!* Video terlalu lama diproses.\n"
            f"Task ID: `{task_id}`\n\n"
            "Coba lagi atau cek status secara manual."
        ),
        parse_mode="Markdown",
    )


async def handle_unknown(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📸 Kirimkan sebuah *gambar* untuk mulai membuat video!\nKetik /help untuk panduan.",
        parse_mode="Markdown",
    )


# ───────────────────────── MAIN ─────────────────────────

def main():
    app = Application.builder().token(TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    app.add_handler(CallbackQueryHandler(handle_duration_choice, pattern=r"^dur_"))
    app.add_handler(CallbackQueryHandler(handle_motion_choice, pattern=r"^mot_"))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_unknown))

    if WEBHOOK_URL:
        # Mode Webhook untuk Railway
        logger.info(f"Starting webhook mode on port {PORT}")
        app.run_webhook(
            listen="0.0.0.0",
            port=PORT,
            url_path=TELEGRAM_TOKEN,
            webhook_url=f"{WEBHOOK_URL}/{TELEGRAM_TOKEN}",
        )
    else:
        # Mode polling untuk development lokal
        logger.info("Starting polling mode (local dev)")
        app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
