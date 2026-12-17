import os
import json
import logging
import telebot
from telebot import types

logging.basicConfig(level=logging.INFO)

FRONTEND_URL = "https://vendedor-ia.onrender.com"
TOKEN = os.environ.get("TELEGRAM_TOKEN")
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

def get_tenant(chat_id):
    return tenants.get(str(chat_id), {"name": "Demo", "mode": "demo"})

load_tenants()

@bot.message_handler(commands=['start'])
def start(m):
    bot.reply_to(m,
    "¡Hola! 👋 Soy Vendedor IA Paraguay 🇵🇾\n\n"
    "Bot Multi-Tenant para empresas AAA. Atiendo, vendo y agendo 24/7 en Telegram y WhatsApp.\n\n"
    "Un solo bot para todas tus sucursales, sin mezclar clientes. 100% separado y privado.\n\n"
    "🇵🇾 PARAGUAY - PRECIOS AAA\n"
    "🟢 PRIMEROS 3 MESES:\n"
    "Instalacion: 1.000.000 Gs.\n"
    "Mensual: 500.000 Gs.\n\n"
    "🔵 DESPUES DE 3 MESES:\n"
    "Instalacion: 3.000.000 Gs.\n"
    "Mensual: 5.000.000 Gs.\n\n"
    "🌎 EXTRANJERO - PRECIOS AAA\n"
    "🟢 PRIMEROS 3 MESES:\n"
    "Instalacion: $397 USD (2.500.000 Gs.)\n"
    "Mensual: $1.190 USD (7.500.000 Gs.)\n\n"
    "🔵 DESPUES DE 3 MESES:\n"
    "Instalacion: $794 USD (5.000.000 Gs.)\n"
    "Mensual: $2.380 USD (15.000.000 Gs.)\n\n"
    "Proba gratis: /start demo\n"
    "Escribi QUIERO y te agendo tu demo gratis.")

@bot.message_handler(commands=['start_demo', 'demo'])
def start_demo(m):
    chat_id = str(m.chat.id)
    tenants[chat_id] = {"name": "Demo", "mode": "demo"}
    save_tenants()
    markup = types.InlineKeyboardMarkup(row_width=1)
    markup.add(
        types.InlineKeyboardButton("🏢 Soy Empresa", callback_data="soy_empresa"),
        types.InlineKeyboardButton("🛍️ Soy Cliente", callback_data="soy_cliente"),
        types.InlineKeyboardButton("🌐 Abrir Panel", url=FRONTEND_URL)
    )
    bot.reply_to(m, "Modo Demo activado ✅\n¿Sos empresa o cliente?", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: True)
def callbacks(call):
    if call.data == "soy_empresa":
        bot.answer_callback_query(call.id, "Modo Empresa activado")
        bot.send_message(call.message.chat.id, "Perfecto. Decime el nombre de tu empresa y qué vendés.")
    elif call.data == "soy_cliente":
        bot.answer_callback_query(call.id, "Modo Cliente activado")
        bot.send_message(call.message.chat.id, "Hola! ¿Qué querés comprar hoy?")

@bot.message_handler(func=lambda m: True)
def handle_all(m):
    t = get_tenant(m.chat.id)
    if m.text and m.text.lower() == "quiero":
        bot.reply_to(m, "¡Genial! Ya te agendo tu demo gratis. Decime el nombre de tu empresa y tu WhatsApp y te escribo.")
        return
    bot.reply_to(m, f"Soy el bot de {t.get('name','Demo')}. Te atiendo 24/7. Escribi /start para ver precios o /start demo para probar.")

if __name__ == "__main__":
    print("BOT ACTIVO - Vendedor IA Paraguay")
    bot.polling(none_stop=True)
