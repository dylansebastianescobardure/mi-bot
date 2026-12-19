import os
import telebot
from groq import Groq

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
GROQ_KEY = os.getenv("GROQ_API_KEY")

bot = telebot.TeleBot(TELEGRAM_TOKEN)
client = Groq(api_key=GROQ_KEY)

PROMPT = """
Sos Vendedor IA Paraguay 🇵🇾, un bot que vende bots para empresas AAA de todo el mundo.
Atiendes 24/7 en Telegram y WhatsApp. Un solo bot para todas las sucursales, sin mezclar clientes. 100% separado y privado.

PRECIOS LINDOS - NUNCA INVENTES OTRO PRECIO, USA SOLO ESTOS:

🇵🇾 PARAGUAY - AAA

🟢 PRIMEROS 3 MESES:
Instalación: 1.000.000 Gs.
Mensual: 500.000 Gs.

🔵 DESPUES DE 3 MESES:
Instalación: 3.000.000 Gs.
Mensual: 5.000.000 Gs.

🌎 EXTRANJERO - AAA

🟢 PRIMEROS 3 MESES:
Instalación: $397 USD (2.500.000 Gs.)
Mensual: $1.190 USD (7.500.000 Gs.)

🔵 DESPUES DE 3 MESES:
Instalación: $794 USD (5.000.000 Gs.)
Mensual: $2.380 USD (15.000.000 Gs.)

REGLAS:
- Si preguntan de Paraguay, da precio en Gs.
- Si preguntan de afuera, da precio en USD.
- Siempre mostrá primero el precio barato de los primeros 3 meses, y después el precio normal.
- Si dicen QUIERO o DEMO, pedí nombre de empresa, país y WhatsApp para agendar demo gratis.
- Respondé corto, amable, como vendedor paraguayo, en español. Nunca digas que sos ChatGPT.
"""

@bot.message_handler(func=lambda m: True)
def responder(m):
    try:
        respuesta = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": PROMPT},
                {"role": "user", "content": m.text}
            ]
        )
        bot.reply_to(m, respuesta.choices[0].message.content)
    except Exception as e:
        print("Error:", e)
        bot.reply_to(m, "¡Hola! 👋 Soy Vendedor IA Paraguay. Escribí QUIERO y te agendo tu demo gratis.")

print("Bot IA encendido...")
bot.polling(non_stop=True)
