import os, threading
from flask import Flask, send_from_directory
import telebot
from groq import Groq

TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
GROQ_KEY = os.environ.get("GROQ_API_KEY")

bot = telebot.TeleBot(TELEGRAM_TOKEN)
groq_client = Groq(api_key=GROQ_KEY)

app = Flask(__name__, static_folder='frontend')
@app.route('/')
def home():
    return send_from_directory('frontend', 'index.html')

# =====================================================
# ACA ESTA TU NEGOCIO AAA - INFINITO
# Para agregar empresa nueva, solo copia una linea
# No hay limite de 80, es SIN FIN
# =====================================================

EMPRESAS = {
    # Codigo : Datos
    "pizza_ita": {
        "nombre": "Pizzeria Don Mario",
        "prompt": "Sos vendedor paraguayo de pizzas, buena onda, hablas con 'amigo, de una'.",
        "productos": "Pizza grande 45mil, Promo 2x90mil, Delivery 30min",
        "whatsapp": "0981123456"
    },
    "cellshop": {
        "nombre": "CellShop San Lorenzo",
        "prompt": "Sos vendedor experto en iPhones, serio, cerras rapido, hablas de cuotas.",
        "productos": "iPhone 15 7.200.000, iPhone 14 5.500.000, 12 cuotas",
        "whatsapp": "0992123456"
    },
    # PARA AGREGAR INFINITO, SOLO COPIA ESTO:
    # "inmobiliaria": {
    #     "nombre": "Inmobiliaria Asuncion",
    #     "prompt": "Sos vendedor de casas...",
    #     "productos": "Casa 350 millones...",
    #     "whatsapp": "0981..."
    # },
    # "clinica": { ... },
    # "autos": { ... },
    # INFINITO, LO QUE QUIERAS
}

clientes = {}

def preguntar_groq(empresa, mensaje):
    prompt = f"""
    Sos vendedor de {empresa['nombre']}.
    Tu personalidad: {empresa['prompt']}
    Tus productos: {empresa['productos']}
    Hablas corto, 2-3 lineas, como WhatsApp paraguayo.
    Si quiere comprar, pedile nombre y zona y pasale este WhatsApp: {empresa['whatsapp']}
    """
    comp = groq_client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": prompt},
            {"role": "user", "content": mensaje}
        ],
        temperature=0.7, max_tokens=300
    )
    return comp.choices[0].message.content

@bot.message_handler(commands=['start'])
def start(m):
    partes = m.text.split()
    if len(partes) == 1:
        bot.reply_to(m, "¡Hola! 👋 Soy Vendedor IA Paraguay 🇵🇾\n\nUsá el link de tu empresa para atenderte.")
        return
    
    codigo = partes[1].strip().lower()
    empresa = EMPRESAS.get(codigo)
    
    if empresa:
        clientes[m.chat.id] = empresa
        bot.reply_to(m, f"¡Hola! 👋 Soy el vendedor de {empresa['nombre']} 🇵🇾\n\n¿Que buscás hoy? Te atiendo al instante, sin esperar.")
    else:
        bot.reply_to(m, "No encontré esa empresa. Verificá el link.")

@bot.message_handler(func=lambda m: True)
def responder(m):
    empresa = clientes.get(m.chat.id)
    if not empresa:
        bot.reply_to(m, "Tocá el link de tu empresa para atenderte bien.")
        return
    try:
        respuesta = preguntar_groq(empresa, m.text)
        bot.reply_to(m, respuesta)
    except Exception as e:
        print(e)
        bot.reply_to(m, "Decime que buscás y te consigo al instante.")

def run_bot():
    print("BOT AAA INFINITO INICIADO - SIN SUPABASE")
    bot.infinity_polling()

if __name__ == '__main__':
    threading.Thread(target=run_bot).start()
    app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 10000)))
