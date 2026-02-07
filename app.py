from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import logging
import uuid
import string
import random
from datetime import datetime

app = Flask(__name__)
app.secret_key = "zibidigram_iron_vault_2026_secure_ultra"

# Loglama ayarları
logging.basicConfig(level=logging.INFO)

# --- GELİŞMİŞ VERİ YAPISI (6 HANELİ PIN + 10 HARFLİ SİSTEM ŞİFRESİ) ---
db = {
    "users": {
        "admin": {
            "id": "1", 
            "username": "admin",
            "pin": "123456", # 6 Haneli PIN
            "system_password": "ZBDG-ADMIN-SECRET", # 10+ Harfli Sistem Şifresi
            "avatar": "https://api.dicebear.com/7.x/avataaars/svg?seed=admin",
            "bio": "Sistem Yöneticisi", 
            "followers": 999, 
            "following": 10
        },
    },
    "posts": []
}

def generate_system_password(length=10):
    """Her kullanıcıya özel 10 harfli benzersiz bir sistem şifresi üretir."""
    # Sadece harflerden oluşan (büyük/küçük karışık) 10 karakterlik dizi
    letters = string.ascii_letters 
    return ''.join(random.choice(letters) for i in range(length))

@app.route('/')
def index():
    if 'user' not in session:
        return redirect(url_for('login'))
    
    current_user = db["users"].get(session['user'])
    posts = sorted(db["posts"], key=lambda x: x.get('timestamp', ''), reverse=True)
    return render_template('main.html', user=current_user, posts=posts, page='feed')

@app.route('/login')
def login():
    if 'user' in session:
        return redirect(url_for('index'))
    return render_template('login.html')

@app.route('/auth_step_1', methods=['POST'])
def auth_step_1():
    """Kullanıcı adını kontrol eder."""
    data = request.get_json()
    username = data.get('username', '').strip().lower()
    
    if len(username) < 3:
        return jsonify({"success": False, "message": "Kullanıcı adı en az 3 karakter olmalı!"})

    exists = username in db["users"]
    avatar = f"https://api.dicebear.com/7.x/avataaars/svg?seed={username}"
    
    return jsonify({
        "success": True, 
        "exists": exists, 
        "avatar": avatar,
        "message": "Lütfen 6 haneli PIN kodunuzu girin." if exists else "Yeni hesap için 6 haneli PIN belirleyin."
    })

@app.route('/auth_step_2', methods=['POST'])
def auth_step_2():
    """6 Haneli PIN ve 10 Harfli Sistem Şifresi kontrolü/üretimi."""
    data = request.get_json()
    username = data.get('username', '').strip().lower()
    pin = data.get('pin', '').strip()

    # 6 HANELİ PIN KONTROLÜ
    if len(pin) != 6 or not pin.isdigit():
        return jsonify({"success": False, "message": "PIN tam olarak 6 rakamdan oluşmalıdır!"})

    if username in db["users"]:
        # Giriş Kontrolü
        if db["users"][username]["pin"] == pin:
            session['user'] = username
            # Sistem şifresini loglara yazdırıyoruz (Güvenlik takibi için)
            logging.info(f"Giriş: {username} | Sistem Şifresi: {db['users'][username]['system_password']}")
            return jsonify({"success": True, "action": "login"})
        else:
            return jsonify({"success": False, "message": "Hatalı PIN!"})
    else:
        # YENİ KAYIT: 10 Harfli Özel Sistem Şifresi Üretimi
        sys_pass = generate_system_password(10)
        
        db["users"][username] = {
            "id": str(uuid.uuid4())[:8],
            "username": username,
            "pin": pin,
            "system_password": sys_pass, # Sadece sistemde olan 10 harfli şifre
            "avatar": f"https://api.dicebear.com/7.x/avataaars/svg?seed={username}",
            "bio": "ZibidiGram'ın kapalı devre sistemine katıldı.",
            "followers": 0,
            "following": 0,
            "friends": ["admin"]
        }
        
        session['user'] = username
        
        return jsonify({
            "success": True, 
            "action": "register",
            "system_password": sys_pass, # Kullanıcıya özel anahtarını gösteriyoruz
            "message": "Kayıt başarılı! 10 Harfli Sistem Şifreniz oluşturuldu."
        })

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 80))
    app.run(host='0.0.0.0', port=port)