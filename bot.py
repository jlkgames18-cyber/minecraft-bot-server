import os
import time
import random
import threading
from flask import Flask
from javascript import require, On

mineflayer = require('mineflayer')

# --- إعدادات السيرفر والبوت ---
SERVER_HOST = 'nexus-world.play.hosting'
SERVER_PORT = 25565
BOT_USERNAME = 'NexusBot'
BOT_PASSWORD = 'nexusbot@2026'
MC_VERSION = False

# --- سيرفر ويب مصغر لإبقاء الاستضافة نشطة ---
app = Flask(__name__)

@app.route('/')
def home():
    return f"<h1>{BOT_USERNAME} is Online on {SERVER_HOST}!</h1>"

def run_web():
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)

# --- منطق عمل البوت المطور ---
def start_bot():
    while True:
        disconnect_event = threading.Event()
        try:
            print(f"[{BOT_USERNAME}] جاري الاتصال بالسيرفر {SERVER_HOST}...")
            
            bot_options = {
                'host': SERVER_HOST,
                'port': SERVER_PORT,
                'username': BOT_USERNAME,
            }
            if MC_VERSION:
                bot_options['version'] = MC_VERSION

            bot = mineflayer.createBot(bot_options)

            @On(bot, 'spawn')
            def handle_spawn(*args):
                print(f"[{BOT_USERNAME}] دخل السيرفر، جاري تنفيذ التسجيل والدخول...")
                
                def auth_and_afk():
                    time.sleep(2)
                    bot.chat(f"/register {BOT_PASSWORD} {BOT_PASSWORD}")
                    time.sleep(2)
                    bot.chat(f"/login {BOT_PASSWORD}")
                    time.sleep(1)
                    bot.chat("NexusBot جاهز لإبقاء السيرفر نشطاً!")

                    # حلقة Anti-AFK ذكية بحركات عشوائية
                    actions = ['jump', 'forward', 'back', 'left', 'right']
                    while not disconnect_event.is_set():
                        try:
                            yaw = random.uniform(-3.14, 3.14)
                            pitch = random.uniform(-0.5, 0.5)
                            bot.look(yaw, pitch)
                            
                            action = random.choice(actions)
                            bot.setControlState(action, True)
                            time.sleep(0.4)
                            bot.setControlState(action, False)
                            
                            wait_time = random.randint(20, 45)
                            disconnect_event.wait(wait_time)
                        except Exception:
                            break

                threading.Thread(target=auth_and_afk, daemon=True).start()

            @On(bot, 'messagestr')
            def handle_message(this, message, *args):
                msg_lower = message.lower()
                if '/register' in msg_lower:
                    bot.chat(f"/register {BOT_PASSWORD} {BOT_PASSWORD}")
                elif '/login' in msg_lower:
                    bot.chat(f"/login {BOT_PASSWORD}")

            @On(bot, 'chat')
            def handle_chat(this, username, message, *args):
                if username == BOT_USERNAME:
                    return
                if message.strip().lower() == '!status':
                    bot.chat(f"أهلاً {username}، أنا {BOT_USERNAME} وأعمل بكفاءة!")

            @On(bot, 'kicked')
            def handle_kicked(this, reason, *args):
                print(f"[{BOT_USERNAME}] تم طرد البوت. السبب: {reason}")
                disconnect_event.set()

            @On(bot, 'error')
            def handle_error(this, err, *args):
                print(f"[{BOT_USERNAME}] خطأ في الاتصال: {err}")

            @On(bot, 'end')
            def handle_end(*args):
                print(f"[{BOT_USERNAME}] انقطع الاتصال بالسيرفر.")
                disconnect_event.set()

            disconnect_event.wait()

        except Exception as e:
            print(f"[{BOT_USERNAME}] فشل بدء البوت: {e}")

        print(f"[{BOT_USERNAME}] إعادة الاتصال بعد 15 ثانية...")
        time.sleep(15)

if __name__ == '__main__':
    threading.Thread(target=run_web, daemon=True).start()
    start_bot()
