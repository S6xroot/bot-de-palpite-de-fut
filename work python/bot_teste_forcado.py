import asyncio
from telegram import Bot
from datetime import datetime, timedelta
import pytz

# Configurações do bot e grupos
TOKEN = "7846287504:AAGq5sDN15wjnXRz-73BH_ZPGOxKptgXKDE"
GROUP_ID_FREE = -1002860222526
GROUP_ID_VIP = -1003148286697

bot = Bot(token=TOKEN)

# Fuso horário UTC
agora = datetime.now(pytz.utc)

# Jogo forçado (Palmeiras x Bragantino amanhã)
jogo_teste = {
    "jogo": "Palmeiras x Bragantino",
    "data": agora + timedelta(seconds=10),  # palpite daqui a 10s
    "palpite": "Vitória do Palmeiras",
    "odd": 1.80,
    "ambas_marcam": "Sim",
    "over_under": "Over 2.5",
    "aviso_enviado": False,
    "palpite_enviado": False
}

# Envia aviso antecipado
async def enviar_aviso(p):
    if not p["aviso_enviado"]:
        hora_local = p["data"].astimezone().strftime('%d/%m %H:%M:%S')
        hora_palpite = (p["data"] - timedelta(seconds=5)).astimezone().strftime('%H:%M:%S')
        mensagem_free = f"🔥 FREE: Próximo jogo: {p['jogo']} às {hora_local} (palpite às {hora_palpite})"
        mensagem_vip = f"💎 VIP: Próximo jogo: {p['jogo']} às {hora_local} (palpite às {hora_palpite})"

        await bot.send_message(chat_id=GROUP_ID_FREE, text=mensagem_free)
        await bot.send_message(chat_id=GROUP_ID_VIP, text=mensagem_vip)
        p["aviso_enviado"] = True
        print("[AVISO] Enviado aviso para ambos os grupos.")

# Envia palpite
async def enviar_palpite(p):
    if not p["palpite_enviado"] and agora >= p["data"] - timedelta(seconds=0):
        mensagem_free = f"🔥 PALPITE FREE:\nJogo: {p['jogo']}\nPalpite: {p['palpite']}\nOdd: {p['odd']}"
        mensagem_vip = f"💎 PALPITE VIP:\nJogo: {p['jogo']}\nPalpite: {p['palpite']}\nOdd: {p['odd']}\nSinais Extras:\n• Ambas Marcam: {p['ambas_marcam']}\n• Over/Under: {p['over_under']}"

        await bot.send_message(chat_id=GROUP_ID_FREE, text=mensagem_free)
        await bot.send_message(chat_id=GROUP_ID_VIP, text=mensagem_vip)
        p["palpite_enviado"] = True
        print("[PALPITE] Enviado para ambos os grupos.")

# Loop principal de teste
async def main():
    print("🚀 BOT DE TESTE COM JOGO FORÇADO INICIADO...")
    while not jogo_teste["palpite_enviado"]:
        await enviar_aviso(jogo_teste)
        await enviar_palpite(jogo_teste)
        await asyncio.sleep(1)

asyncio.run(main())
