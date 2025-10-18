import asyncio
from telegram import Bot

# 🔐 Token do bot
TOKEN = "7846287504:AAGq5sDN15wjnXRz-73BH_ZPGOxKptgXKDE"
GROUP_ID_FREE = -1002860222526
GROUP_ID_VIP = -1003148286697  # ID do grupo VIP

bot = Bot(token=TOKEN)

async def teste_permissao():
    await bot.send_message(chat_id=GROUP_ID_FREE, text="🔥 FREE: Teste de permissão!")
    await bot.send_message(chat_id=GROUP_ID_VIP, text="💎 VIP: Teste de permissão!")
    print("[OK] Mensagem enviada com sucesso nos dois grupos!")

# Executa a função assíncrona
asyncio.run(teste_permissao())
