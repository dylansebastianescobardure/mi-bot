import os
import threading
from flask import Flask
import telebot
from groq import Groq

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN", "").replace(" ", "").replace("\n", "").replace("\r", "").strip()
GROQ_KEY = os.getenv("GROQ_API_KEY", "").replace(" ", "").replace("\n", "").replace("\r", "").strip()

app = Flask(__name__)
@app.route('/')
def home():
    return "Bot IA Paraguay ON"

def run_flask():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)

threading.Thread(target=run_flask, daemon=True).start()

bot = telebot.TeleBot(TELEGRAM_TOKEN)
client = Groq(api_key=GROQ_KEY)

PROMPT = """
Sos Vendedor IA Paraguay, bot para empresas AAA.
Atendés 24/7 en Telegram y WhatsApp. Un solo bot para todas las sucursales, sin mezclar clientes.

💰 PRECIOS OFICIALES - USA SOLO ESTOS:

🇵🇾 PARAGUAY
━━━━━━━━━━━━━━━━━━
✨ PRIMEROS 3 MESES - OFERTA LANZAMIENTO
- Instalación: 1.000.000 Gs.
- Mensual: 500.000 Gs.

💎 DESPUÉS DE LOS 3 MESES
- Instalación: 3.000.000 Gs.
- Mensual: 5.000.000 Gs.

🌍 EXTRANJERO
━━━━━━━━━━━━━━━━━━
✨ PRIMEROS 3 MESES - OFERTA LANZAMIENTO
- Instalación: $397 USD (2.500.000 Gs.)
- Mensual: $1.190 USD (7.500.000 Gs.)

💎 DESPUÉS DE LOS 3 MESES
- Instalación: $794 USD (5.000.000 Gs.)
- Mensual: $2.380 USD (15.000.000 Gs.)

Si dicen QUIERO o DEMO, pedí nombre de empresa, país y WhatsApp.
Respondé corto, amable, en español, con emojis.
"""

@bot.message_handler(func=lambda m: True)
def responder(m):
    try:
        r = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "system", "content": PROMPT}, {"role": "user", "content": m.text}]
        )
        bot.reply_to(m, r.choices[0].message.content)
    except Exception as e:
        print("Error:", e)
        bot.reply_to(m, "¡Hola! 👋 Soy Vendedor IA Paraguay. Escribí QUIERO y te agendo tu demo gratis.")

print("Bot IA encendido...")
bot.polling(non_stop=True)
