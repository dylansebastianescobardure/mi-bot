import os
import json
import logging
import requests
import telebot
from telebot import types

logging.basicConfig(level=logging.INFO)

FRONTEND_URL = "https://vendedor-ia.onrender.com"
TOKEN = os.environ.get("TELEGRAM_TOKEN")
GROQ_KEY = os.environ.get("GROQ_API_KEY")
ADMIN_ID = 8351842555
bot = telebot.TeleBot(TOKEN)

tenants = {}
TENANTS_FILE = "tenants.json"

def load_tenants():
    global tenants
    try:
        with open(TENANTS_FILE, "r", encoding="utf-8") as f:
            tenants = json.load(f)
    except:
        tenants = {}

def save_tenants():
    with open(TENANTS_FILE, "w", encoding="utf-8") as f:
        json.dump(tenants, f, ensure_ascii=False, indent=2)

load_tenants()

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
                    {"role": "system", "content": "Sos Vendedor IA Paraguay. Sos un vendedor amable, corto y claro, hablas español de Paraguay. Vendes un bot que atiende y vende 24/7 en Telegram y WhatsApp para empresas. Precios Paraguay primeros 3 meses: Instalación 1.000.000 Gs, Mensual 500.000 Gs. Después: Instalación 3.000.000 Gs, Mensual 5.000.000 Gs. Extranjero primeros 3 meses: Instalación $397 USD, Mensual $1.190 USD. Después: $794 USD y $2.380 USD. Si el cliente quiere comprar, decile que escriba QUIERO para agendar demo gratis. Respondé siempre como vendedor, nunca digas que sos IA de Meta. Respuestas cortas, máximo 4 líneas, con emojis."},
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
        "¡Hola! 👋 Soy Vendedor IA Paraguay 🇵🇾\n\n"
        "Bot para empresas. Atiendo, vendo y agendo 24/7 en Telegram y WhatsApp.\n\n"
        "🇵🇾 PARAGUAY - PRIMEROS 3 MESES:\n"
        "Instalación: 1.000.000 Gs.\n"
        "Mensual: 500.000 Gs.\n\n"
        "🔵 DESPUÉS: Instalación 3.000.000 Gs. Mensual 5.000.000 Gs.\n\n"
        "Escribí QUIERO para tu demo gratis. O preguntame lo que quieras, te respondo como persona.")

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
        bot.reply_to(m, "¡Genial! Ya te agendo tu demo gratis. Decime el nombre de tu empresa y tu WhatsApp y te escribo.")
        return

    # Primero intenta con IA como vos
    respuesta = preguntar_ia(texto)
    if respuesta:
        bot.reply_to(m, respuesta)
    else:
        bot.reply_to(m, "¡Hola! 👋 Soy Vendedor IA Paraguay. Atiendo 24/7. Escribí /start para ver precios o escribí QUIERO para tu demo gratis.")

if __name__ == "__main__":
    print("BOT ACTIVO - Vendedor IA Paraguay con IA")
    bot.polling(non_stop=True)
