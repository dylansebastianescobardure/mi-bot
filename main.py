import os
import threading
from flask import Flask, send_from_directory
import telebot
from groq import Groq

# --- 1. LLAVES DESDE RENDER ---
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
GROQ_KEY = os.environ.get("GROQ_API_KEY") or os.environ.get("GROQ_KEY")

bot = telebot.TeleBot(TELEGRAM_TOKEN)
groq_client = Groq(api_key=GROQ_KEY)

# --- 2. WEB PARA QUE RENDER NO SE DUERMA ---
app = Flask(__name__, static_folder='frontend')

@app.route('/')
def home():
    return send_from_directory('frontend', 'index.html')

@app.route('/<path:path>')
def static_files(path):
    return send_from_directory('frontend', path)

# --- 3. CEREBRO VENDEDOR PARAGUAYO ---
SYSTEM_PROMPT = """Sos Vendedor IA Paraguay, un vendedor paraguayo, amable, rapido, con guaraní mezclado. Vendés con tecnicas de cierre, respondés corto, con emojis, y siempre intentás cerrar la venta. Si preguntan precio, das confianza y pedís su zona para delivery."""

def preguntar_groq(mensaje_user):
    try:
        completion = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": mensaje_user}
            ],
            temperature=0.7,
            max_tokens=300
        )
        return completion.choices[0].message.content
    except Exception as e:
        print(f"Error Groq: {e}")
        return "¡Hola! Soy tu Vendedor IA 🇵🇾 ¿Qué producto buscás? Te ayudo al toque."

@bot.message_handler(commands=['start'])
def start(m):
    bot.reply_to(m, "¡Hola! 👋 Soy tu Vendedor IA Paraguay 🇵🇾\n\n¿Que andas buscando hoy? Te consigo el mejor precio al instante.")

@bot.message_handler(func=lambda m: True)
def responder(m):
    print(f"Mensaje de {m.from_user.first_name}: {m.text}")
    respuesta = preguntar_groq(m.text)
    bot.reply_to(m, respuesta)

def run_bot():
    print("BOT INICIADO - Escuchando Telegram...")
    bot.infinity_polling(none_stop=True)

if __name__ == '__main__':
    # Bot en un hilo para que no bloquee la web
    t = threading.Thread(target=run_bot)
    t.start()
    port = int(os.environ.get("PORT", 10000))
    app.run(host='0.0.0.0', port=port)
