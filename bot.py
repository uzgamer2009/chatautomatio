import asyncio
import logging
import os
from aiogram import Bot, Dispatcher, F, Router
from aiogram.types import Message
from google import genai
from google.genai import types

# Environment Variables (Render'ga qo'yiladi)
BOT_TOKEN = os.getenv("BOT_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# AI uchun ko'rsatma (System Prompt) - o'zingizga moslab o'zgartiring
SYSTEM_INSTRUCTION = (
    "Sen Telegram shaxsiy yordamchimsan. Mening ismim Fa"
    "Menga yozgan odamlarga o'zbek tilida, qisqa, tushunarli va xushmuomala javob ber. "
    "Agar aniq bilmasang, tez orada o'zim javob berishimni ayt."
)

# Gemini va Aiogram sozlamalari
ai_client = genai.Client(api_key=GEMINI_API_KEY)
router = Router()


@router.business_message(F.text)
async def handle_business_message(message: Message):
    # O'zingiz yozgan xabarlarga bot javob bermasligi uchun tekshiruv
    if message.from_user.id == message.chat.id:
        try:
            # Gemini'ga so'rov yuborish
            response = ai_client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=message.text,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_INSTRUCTION,
                    temperature=0.7,
                ),
            )

            reply_text = response.text
            if reply_text:
                # business_connection_id avtomatik uzatiladi
                await message.answer(reply_text)
        except Exception as e:
            logging.error(f"AI xatolik: {e}")


async def main():
    logging.basicConfig(level=logging.INFO)
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()
    dp.include_router(router)

    # Webhook'ni tozalab, pollingni boshlash
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
