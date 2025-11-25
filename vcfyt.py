import asyncio
from pyrogram import Client, filters
from pyrogram.types import Message
from pytgcalls import PyTgCalls
from pytgcalls.types.input_stream import AudioStream
from pytgcalls.types.input_stream.quality import HighQualityAudio
import os

# --- CONFIGURATION ---
# Replace these with your own values
API_ID = 20898349  # Your API ID from my.telegram.org
API_HASH = "9fdb830d1e435b785f536247f49e7d87"  # Your API Hash
STRING_SESSION = "BQE-4i0ATEUTJrONIEvASz7hl-HPfSFLJkDK7DX2YsoLr1j_nkqqGxDGEsyeL-RlRmThTd2-E-F7475AkGhL1Fo6FTrwhKi0ySJ51ZKRpmsAj2vPYQ6b73jBTcGK21jpTC6O3o2CvA3tIRzVno_nhmV838DGkpvf06XjZtqZzabAC1cVETWLiCDoOG1zYsbqQWcqFzA-MNmXJdTQKvWEevaFdjWyZuaFlP0X9HW40qJCB1hxXZe5yjeEODiTMyQRCzpOs1ac1A-zQA56zRoYUFvGUVEq2LGsgXxQNbvQAGz5-rvgdBjDq-0_8s_dLqR7lnWDU-Rv71qjF2azR2dhsnpAtoVnHgAAAAHKarFXAA"  # From a session generator

# The chat where you want to run the booster
TARGET_CHAT_ID = -1002564592666  # MUST be an integer (e.g., -100...)

# FFmpeg command for boosting volume
# "volume=2.0" means 200% volume. Change as needed.
# "-re" flags to read input at its native frame rate.
# "-f s16le -ac 1 -ar 48000" specifies the audio format PyTgCalls expects.
FFMPEG_CMD = "ffmpeg -re -i - -filter:a volume=2.0 -f s16le -ac 1 -ar 48000 pipe:1"

# --- INITIALIZATION ---
app = Client("vc_booster", api_id=API_ID, api_hash=API_HASH, in_memory=True)
calls = PyTgCalls(app)

# Flag to control the booster
is_boosting = False

# --- FUNCTIONS ---
async def get_ffmpeg_audio_stream():
    """
    This function creates a process that pipes audio to FFmpeg.
    PyTgCalls will handle the input/output piping automatically.
    """
    proc = await asyncio.create_subprocess_shell(
        FFMPEG_CMD,
        stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE
    )
    return AudioStream(
        proc,
        HighQualityAudio()
    )

# --- HANDLERS ---
@app.on_message(filters.command("start", prefixes=".") & filters.me)
async def start_boost(_, message: Message):
    global is_boosting
    if is_boosting:
        await message.reply("Voice booster is already running.")
        return

    try:
        await calls.join_group_call(TARGET_CHAT_ID, await get_ffmpeg_audio_stream())
        is_boosting = True
        await message.reply(f"✅ Voice booster started in chat `{TARGET_CHAT_ID}`.")
    except Exception as e:
        await message.reply(f"❌ Failed to start booster: {e}")

@app.on_message(filters.command("stop", prefixes=".") & filters.me)
async def stop_boost(_, message: Message):
    global is_boosting
    if not is_boosting:
        await message.reply("Voice booster is not running.")
        return

    try:
        await calls.leave_group_call(TARGET_CHAT_ID)
        is_boosting = False
        await message.reply("🛑 Voice booster stopped.")
    except Exception as e:
        await message.reply(f"❌ Failed to stop booster: {e}")

@app.on_message(filters.command("ping", prefixes=".") & filters.me)
async def ping(_, message: Message):
    await message.reply("Pong! The bot is running.")

# --- RUN ---
print("Starting VC Booster Userbot...")
calls.start()
print("Userbot is running. Use .start and .stop commands.")
app.run()
