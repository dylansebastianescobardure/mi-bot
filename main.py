import os
import threading
from flask import Flask
import telebot
from groq import Groq

TELEGRAM_TOKEN = (os.getenv("TELEGRAM_TOKEN") or "").strip().replace(" ", "").replace("\n", "")
GROQ_KEY = (os.getenv("GROQ_API_KEY") or "").strip().replace(" ", "").replace("\n", "")

bot = telebot.TeleBot(TELEGRAM_TOKEN)
client = Groq(api_key=GROQ_KEY)

app = Flask(__name__)

@app.route('/')
def home():
    return "Bot IA encendido..."

def run_flask():
    port = int(os.getenv("PORT", 10000))
    app.run(host="0.0.0.0", port=port)

@bot.message_handler(func=lambda m: True)
def responder(message):
    try:
        texto = message.text or ""
        resp = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": """Sos Vendedor IA Paraguay. Vendés bots de WhatsApp y Telegram. Respondé corto, con emojis, en español o inglés según te hablen.

SIEMPRE QUE PREGUNTEN PRECIO, MOSTRÁ ESTO TAL CUAL, NO INVENTES OTROS:

🇵🇾 PARAGUAY

1. Inicio
Instalación: 1.000.000 Gs.
Promo: 500.000 Gs. x 5 meses
Después: 1.000.000 Gs. / mes

2. Con PC
Instalación: 2.000.000 Gs.
Promo: 1.000.000 Gs. x 5 meses
Después: 2.000.000 Gs. / mes

🌎 EXTRANJERO

Instalación: 5.000.000 Gs.
Promo: 7.500.000 Gs. x 5 meses
Después: 15.000.000 Gs. / mes

Explicá: La promo es para que prueben 5 meses a mitad de precio. Después queda precio normal.
Si dice QUIERO / I WANT, decile que le agendás demo gratis."""},
                {"role": "user", "content": texto}
            ],
            temperature=0.7,
            max_tokens=600
        )
        bot.reply_to(message, resp.choices[0].message.content)
    except Exception as e:
        print(f"Error Groq: {e}")
        bot.reply_to(message, "¡Hola! 👋 Soy Vendedor IA Paraguay.\n\n🇵🇾 PARAGUAY\n\n1. Inicio\nInstalación: 1.000.000 Gs.\nPromo: 500.000 Gs. x 5 meses\nDespués: 1.000.000 Gs. / mes\n\n2. Con PC\nInstalación: 2.000.000 Gs.\nPromo: 1.000.000 Gs. x 5 meses\nDespués: 2.000.000 Gs. / mes\n\n🌎 EXTRANJERO\nInstalación: 5.000.000 Gs.\nPromo: 7.500.000 Gs. x 5 meses\nDespués: 15.000.000 Gs. / mes\n\nEscribí QUIERO y te agendo demo gratis.")

if __name__ == "__main__":
    threading.Thread(target=run_flask, daemon=True).start()
    print("Bot IA encendido...")
    bot.infinity_polling()
