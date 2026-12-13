import os
import time
import random
import threading
from flask import Flask
from javascript import require, On

# استدعاء مكتبة mineflayer
mineflayer = require('mineflayer')

# --- إعدادات السيرفر والبوت ---
SERVER_HOST = 'nexus-world.play.hosting'  # مثال: myserver.aternos.me
SERVER_PORT = 25565                  # البورت
BOT_USERNAME = 'NexusBot'            # اسم البوت في السيرفر
MC_VERSION = False                   # False لاكتشاف الإصدار تلقائياً (أو اكتب '1.21.1')

# --- سيرفر ويب مصغر لإبقاء الاستضافة نشطة ---
app = Flask(__name__)

@app.route('/')
def home():
    return f"<h1>{BOT_USERNAME} is Online and Running!</h1>"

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
                print(f"[{BOT_USERNAME}] دخل السيرفر بنجاح!")
                bot.chat("NexusBot جاهز لإبقاء السيرفر نشطاً!")
                
                # حلقة Anti-AFK ذكية بحركات عشوائية
                def smart_anti_afk():
                    actions = ['jump', 'forward', 'back', 'left', 'right']
                    while not disconnect_event.is_set():
                        try:
                            # تحريك الرأس عشوائياً
                            yaw = random.uniform(-3.14, 3.14)
                            pitch = random.uniform(-0.5, 0.5)
                            bot.look(yaw, pitch)
                            
                            # اختيار حركة عشوائية
                            action = random.choice(actions)
                            bot.setControlState(action, True)
                            time.sleep(0.4)
                            bot.setControlState(action, False)
                            
                            # انتظار وقت عشوائي بين 20 و 45 ثانية
                            wait_time = random.randint(20, 45)
                            disconnect_event.wait(wait_time)
                        except Exception:
                            break

                threading.Thread(target=smart_anti_afk, daemon=True).start()

            @On(bot, 'chat')
            def handle_chat(this, username, message, *args):
                if username == BOT_USERNAME:
                    return
                # أمر لفحص حالة البوت داخل اللعبة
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

            # انتظار حدوث قطع للاتصال قبل إعادة المحاولة
            disconnect_event.wait()

        except Exception as e:
            print(f"[{BOT_USERNAME}] فشل بدء البوت: {e}")

        print(f"[{BOT_USERNAME}] إعادة الاتصال بعد 15 ثانية...")
        time.sleep(15)

if __name__ == '__main__':
    # تشغيل سيرفر الويب في الخلفية
    threading.Thread(target=run_web, daemon=True).start()
    # تشغيل البوت
    start_bot()
