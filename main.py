import os, threading
from flask import Flask, send_from_directory
import telebot
from groq import Groq
from supabase import create_client

TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
GROQ_KEY = os.environ.get("GROQ_API_KEY")
SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")

bot = telebot.TeleBot(TELEGRAM_TOKEN)
groq_client = Groq(api_key=GROQ_KEY)
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

app = Flask(__name__, static_folder='frontend')
@app.route('/')
def home():
    return send_from_directory('frontend', 'index.html')

# NO HAY LIMITE - CUALQUIER CODIGO QUE VENGA DE SUPABASE FUNCIONA
clientes = {}

def get_empresa(codigo):
    # Busca en Supabase, si existe, funciona. No importa si son 1 o 10000
    res = supabase.table("empresas").select("*").eq("id", codigo).execute()
    if res.data:
        return res.data[0]
    return None

def preguntar_groq(empresa, mensaje):
    prompt = f"""
    Sos vendedor de {empresa['nombre']}.
    Tu personalidad: {empresa['prompt']}
    Tus productos y precios: {empresa['productos']}
    Hablas como paraguayo, corto, 2-3 lineas, queres cerrar la venta.
    Si quiere comprar, pedile nombre y zona.
    Tu WhatsApp para cerrar: {empresa['whatsapp']}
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
    # Si viene sin codigo, es tu bot general
    if len(partes) == 1:
        bot.reply_to(m, "¡Hola! 👋 Soy Vendedor IA Paraguay 🇵🇾\n\nPara atenderte como tu empresa, usá tu link especial.\nEj: t.me/TuBot?start=tu_empresa")
        return
    
    codigo = partes[1].strip().lower()
    empresa = get_empresa(codigo)
    
    if empresa:
        clientes[m.chat.id] = empresa
        bot.reply_to(m, f"¡Hola! 👋 Soy el vendedor de {empresa['nombre']} 🇵🇾\n\n¿Que buscás hoy? Te atiendo al instante.")
    else:
        bot.reply_to(m, f"No encontré la empresa '{codigo}'. Verificá tu link.")

@bot.message_handler(func=lambda m: True)
def responder(m):
    empresa = clientes.get(m.chat.id)
    if not empresa:
        bot.reply_to(m, "Tocá el link de tu empresa para que te atienda bien.")
        return
    try:
        respuesta = preguntar_groq(empresa, m.text)
        bot.reply_to(m, respuesta)
    except Exception as e:
        print(e)
        bot.reply_to(m, "Decime que buscás y te consigo ahora mismo.")

def run_bot():
    print("BOT MAESTRO INFINITO INICIADO - SIN LIMITE")
    bot.infinity_polling()

if __name__ == '__main__':
    threading.Thread(target=run_bot).start()
    app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 10000)))
