import os
from flask import Flask
import threading
app = Flask(__name__)
@app.route('/')
def home():
    return "Bot Activo - Vendedor IA"
def run_web():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
threading.Thread(target=run_web, daemon=True).start()

import json
import logging
import requests
import telebot

logging.basicConfig(level=logging.INFO)
TOKEN = os.environ.get("TELEGRAM_TOKEN")
GROQ_KEY = os.environ.get("GROQ_API_KEY")
bot = telebot.TeleBot(TOKEN)

def preguntar_ia(texto_usuario):
    if not GROQ_KEY:
        return None
    try:
        r = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {GROQ_KEY}", "Content-Type": "application/json"},
            json={
                "model": "llama-3.3-70b-versatile",
                "messages": [
                    {"role": "system", "content": "Sos Vendedor IA, un vendedor global, amable, corto y claro, hablas español neutro. Vendes un bot que atiende y vende 24/7 en Telegram y WhatsApp para empresas de cualquier país. Precios lanzamiento primeros 3 meses: Instalación $397 USD, Mensual $1.190 USD. Después: Instalación $794 USD, Mensual $2.380 USD. También aceptas Guaraníes si el cliente es de Paraguay. Si el cliente quiere comprar, decile que escriba QUIERO para agendar demo gratis. Respondé siempre como vendedor, nunca digas que sos IA de Meta. Respuestas cortas, máximo 4 líneas, con emojis. Nunca digas que solo sos de un país."},
                    {"role": "user", "content": texto_usuario}
                ],
                "temperature": 0.7,
                "max_tokens": 250
            },
            timeout=20
        )
        data = r.json()
        return data["choices"][0]["message"]["content"]
    except Exception as e:
        print("Error Groq:", e)
        return None

@bot.message_handler(commands=['start'])
def start(m):
    bot.reply_to(m,
        "¡Hola! 👋 Soy Vendedor IA 🤖\n\n"
        "Bot para empresas de TODO el mundo. Atiendo, vendo y agendo 24/7 en Telegram y WhatsApp.\n\n"
        "🚀 PRECIOS LANZAMIENTO - PRIMEROS 3 MESES:\n"
        "Instalación: $397 USD\n"
        "Mensual: $1.190 USD\n\n"
        "🔵 DESPUÉS:\n"
        "Instalación: $794 USD\n"
        "Mensual: $2.380 USD\n\n"
        "Escribí QUIERO para tu demo gratis. O preguntame lo que quieras.")

@bot.message_handler(commands=['demo'])
def demo(m):
    bot.reply_to(m, "Modo Demo ✅ ¿Sos empresa o cliente? Decime qué vendés y te armo tu bot.")

@bot.message_handler(func=lambda m: True)
def handle_all(m):
    if not m.text:
        return
    texto = m.text.strip()
    if texto.startswith("/"):
        return
    if "quiero" in texto.lower():
        bot.reply_to(m, "¡Genial! Ya te agendo tu demo gratis. Decime el nombre de tu empresa, tu país y tu WhatsApp y te escribo.")
        return
    respuesta = preguntar_ia(texto)
    if respuesta:
        bot.reply_to(m, respuesta)
    else:
        bot.reply_to(m, "¡Hola! 👋 Soy Vendedor IA. Atiendo 24/7 para todo el mundo. Escribí /start para ver precios o escribí QUIERO para tu demo gratis.")

if __name__ == "__main__":
    print("BOT ACTIVO - Vendedor IA con IA")
    bot.polling(non_stop=True)
