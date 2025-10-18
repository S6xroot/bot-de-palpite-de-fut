import asyncio
import requests
from telegram import Bot
from datetime import datetime, timedelta
import pytz
import random

TOKEN = "7846287504:AAGq5sDN15wjnXRz-73BH_ZPGOxKptgXKDE"
GROUP_ID_FREE = -1002860222526
GROUP_ID_VIP = -1003148286697
API_KEY = "295323f8046337c922ccb22da1a74bfe"

bot = Bot(token=TOKEN)

API_URL = "https://v3.football.api-sports.io/fixtures"
ODDS_URL = "https://v3.football.api-sports.io/odds"
BOOKMAKERS = "1"  # você pode alterar se quiser pegar outro bookmaker
headers = {'x-apisports-key': API_KEY}

HOURS_BEFORE_PALPITE = 2
HOURS_BEFORE_AVISO = 3

# Pega todos os jogos da semana
def pegar_jogos_semana():
    data_inicio = datetime.now().strftime('%Y-%m-%d')
    data_fim = (datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d')
    params = {'from': data_inicio, 'to': data_fim}
    response = requests.get(API_URL, headers=headers, params=params)
    data = response.json()
    jogos = data.get("response", [])
    palpites = []

    for jogo in jogos:
        fixture_id = jogo["fixture"]["id"]
        home = jogo["teams"]["home"]["name"]
        away = jogo["teams"]["away"]["name"]
        data_jogo_utc = datetime.strptime(jogo["fixture"]["date"], "%Y-%m-%dT%H:%M:%S%z")

        # Pega odds do jogo
        odds_params = {'fixture': fixture_id}
        odds_res = requests.get(ODDS_URL, headers=headers, params=odds_params).json()

        # Sinais extras
        ambas_marcam = random.choice(["Sim", "Não"])  # Exemplo simplificado
        over_under = random.choice(["Over 2.5", "Under 2.5"])  # Exemplo simplificado

        if odds_res.get("response"):
            try:
                markets = odds_res["response"][0]["bookmakers"][0]["bets"][0]["values"]
                odds_home = float(markets[0]["odd"])
                odds_draw = float(markets[1]["odd"])
                odds_away = float(markets[2]["odd"])

                menor = min(odds_home, odds_draw, odds_away)
                if menor == odds_home:
                    palpite = f"Vitória do {home}"
                    odd = odds_home
                elif menor == odds_away:
                    palpite = f"Vitória do {away}"
                    odd = odds_away
                else:
                    palpite = "Empate"
                    odd = odds_draw

                palpites.append({
                    "jogo": f"{home} x {away}",
                    "data": data_jogo_utc,
                    "palpite": palpite,
                    "odd": odd,
                    "ambas_marcam": ambas_marcam,
                    "over_under": over_under,
                    "aviso_enviado": False,
                    "palpite_enviado": False
                })
            except Exception as e:
                print(f"[ERRO] Não foi possível pegar odds para {home} x {away}: {e}")
    return palpites

# Envia aviso antecipado com lista de jogos
async def enviar_aviso(palpites):
    agora = datetime.now(pytz.utc)
    jogos_vip = [p for p in palpites if not p["aviso_enviado"] and 0 <= (p["data"] - agora).total_seconds() <= 24*3600]
    jogos_free = jogos_vip[::2]  # metade dos jogos para FREE

    def construir_mensagem(jogos, grupo):
        mensagem = f"⚡ PRÓXIMOS JOGOS ({grupo})\n\n"
        for p in jogos:
            hora_local = p["data"].astimezone().strftime('%d/%m %H:%M')
            hora_palpite = (p["data"] - timedelta(hours=HOURS_BEFORE_PALPITE)).astimezone().strftime('%H:%M')
            mensagem += f"• {p['jogo']} às {hora_local} (palpite será enviado às {hora_palpite})\n"
        return mensagem

    if jogos_free:
        await bot.send_message(chat_id=GROUP_ID_FREE, text="🔥 FREE: " + construir_mensagem(jogos_free, "FREE"))
    if jogos_vip:
        await bot.send_message(chat_id=GROUP_ID_VIP, text="💎 VIP: " + construir_mensagem(jogos_vip, "VIP"))

    for p in jogos_vip:
        p["aviso_enviado"] = True
    print("[AVISO] Mensagens enviadas!")

# Envia palpite final
async def enviar_palpite(p):
    # Mensagem VIP com sinais extras
    mensagem_vip = f"""
💎 PALPITE AUTOMÁTICO ⚽
Jogo: {p['jogo']}
Data: {p['data'].strftime('%d/%m/%Y %H:%M')}
Palpite: {p['palpite']}
Odd: {p['odd']}
Sinais Extras:
• Ambas Marcam: {p['ambas_marcam']}
• Over/Under 2.5: {p['over_under']}
"""

    # Mensagem FREE simples
    mensagem_free = f"""
🔥 PALPITE ⚽
Jogo: {p['jogo']}
Data: {p['data'].strftime('%d/%m/%Y %H:%M')}
Palpite: {p['palpite']}
Odd: {p['odd']}
"""

    await bot.send_message(chat_id=GROUP_ID_FREE, text=mensagem_free)
    await bot.send_message(chat_id=GROUP_ID_VIP, text=mensagem_vip)
    print(f"[PALPITE] Enviado: {p['jogo']}")
    p["palpite_enviado"] = True

# Loop principal
async def main():
    print("🚀 BOT VIP/ FREE COMPLETO INICIADO...")
    palpites = pegar_jogos_semana()

    while True:
        agora = datetime.now(pytz.utc)
        await enviar_aviso(palpites)

        for p in palpites:
            if not p["palpite_enviado"] and p["data"] - timedelta(hours=HOURS_BEFORE_PALPITE) <= agora:
                await enviar_palpite(p)

        await asyncio.sleep(300)

asyncio.run(main())
