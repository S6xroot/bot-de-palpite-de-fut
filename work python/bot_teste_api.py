import asyncio
import requests
from telegram import Bot
from datetime import datetime, timedelta
import pytz
import random

# Configurações do bot e grupos
TOKEN = "7846287504:AAGq5sDN15wjnXRz-73BH_ZPGOxKptgXKDE"
GROUP_ID_FREE = -1002860222526
GROUP_ID_VIP = -1003148286697
API_KEY = "295323f8046337c922ccb22da1a74bfe"

bot = Bot(token=TOKEN)

# API endpoints
API_FIXTURES = "https://v3.football.api-sports.io/fixtures"
API_ODDS = "https://v3.football.api-sports.io/odds"
HEADERS = {'x-apisports-key': API_KEY}

# Teste rápido: avisos 10 segundos antes do palpite
HOURS_BEFORE_PALPITE = 0.003  # ~10 segundos
HOURS_BEFORE_AVISO = 0.006    # ~20 segundos

# ID da liga e temporada (Brasileirão Série A 2025)
LEAGUE_ID = 71
SEASON = 2025

# Pega jogos de amanhã
def pegar_jogos_amanha():
    data_amanha = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
    params = {
        'from': data_amanha,
        'to': data_amanha,
        'league': LEAGUE_ID,
        'season': SEASON
    }
    response = requests.get(API_FIXTURES, headers=HEADERS, params=params)
    data = response.json()
    jogos = []

    for jogo in data.get("response", []):
        fixture_id = jogo["fixture"]["id"]
        home = jogo["teams"]["home"]["name"]
        away = jogo["teams"]["away"]["name"]
        data_jogo_utc = datetime.strptime(jogo["fixture"]["date"], "%Y-%m-%dT%H:%M:%S%z")

        # Odds
        odds_params = {'fixture': fixture_id}
        odds_res = requests.get(API_ODDS, headers=HEADERS, params=odds_params).json()

        # Sinais extras
        ambas_marcam = random.choice(["Sim", "Não"])
        over_under = random.choice(["Over 2.5", "Under 2.5"])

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

                jogos.append({
                    "jogo": f"{home} x {away}",
                    "data": data_jogo_utc,
                    "palpite": palpite,
                    "odd": odd,
                    "ambas_marcam": ambas_marcam,
                    "over_under": over_under,
                    "aviso_enviado": False,
                    "palpite_enviado": False
                })
            except:
                continue
    return jogos

# Envia aviso antecipado
async def enviar_aviso(jogos):
    agora = datetime.now(pytz.utc)
    jogos_vip = [p for p in jogos if not p["aviso_enviado"]]
    jogos_free = jogos_vip[::2]  # metade para FREE

    def construir_mensagem(jogos_lista, grupo):
        mensagem = f"⚡ PRÓXIMOS JOGOS ({grupo})\n\n"
        for p in jogos_lista:
            hora_local = p["data"].astimezone().strftime('%d/%m %H:%M')
            hora_palpite = (p["data"] - timedelta(hours=HOURS_BEFORE_PALPITE)).astimezone().strftime('%H:%M:%S')
            mensagem += f"• {p['jogo']} às {hora_local} (palpite será enviado às {hora_palpite})\n"
        return mensagem

    if jogos_free:
        await bot.send_message(chat_id=GROUP_ID_FREE, text="🔥 FREE: " + construir_mensagem(jogos_free, "FREE"))
    if jogos_vip:
        await bot.send_message(chat_id=GROUP_ID_VIP, text="💎 VIP: " + construir_mensagem(jogos_vip, "VIP"))

    for p in jogos_vip:
        p["aviso_enviado"] = True

# Envia palpite real
async def enviar_palpite(p):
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
    mensagem_free = f"""
🔥 PALPITE ⚽
Jogo: {p['jogo']}
Data: {p['data'].strftime('%d/%m/%Y %H:%M')}
Palpite: {p['palpite']}
Odd: {p['odd']}
"""

    await bot.send_message(chat_id=GROUP_ID_FREE, text=mensagem_free)
    await bot.send_message(chat_id=GROUP_ID_VIP, text=mensagem_vip)
    p["palpite_enviado"] = True

