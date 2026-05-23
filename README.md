# 🛡️ APK Malware Scanner Bot — Setup Guide

## 📁 Files Structure
```
apk_scanner_bot/
├── bot.py           # Main bot file
├── scanner.py       # Malware scanning logic
├── animations.py    # Progress animations
├── requirements.txt # Dependencies
└── README.md        # Ye file
```

---

## ⚙️ Step 1 — Bot Token Lena

1. Telegram mein **@BotFather** open karein
2. `/newbot` type karein
3. Apne bot ka naam dein (e.g. `APK Scanner`)
4. Username dein (e.g. `apk_scanner_bot`)
5. BotFather aapko ek **token** dega jaise:
   ```
   7123456789:AAF_abcdefghijklmnopqrstuvwxyz12345
   ```
6. `bot.py` mein yeh line update karein:
   ```python
   BOT_TOKEN = "YAHAN_APNA_TOKEN_DAALO"
   ```

---

## 📦 Step 2 — Storage Group ID Lena

1. Telegram mein ek **private group** banao
2. Apne bot ko us group mein **admin** banao
3. Group ID nikalne ke liye:
   - Group mein koi bhi message bhejo
   - Browser mein `https://api.telegram.org/bot<TOKEN>/getUpdates` open karo
   - Response mein `"chat":{"id": -100XXXXXXXXXX}` dhundo
4. `bot.py` mein update karo:
   ```python
   STORAGE_GROUP_ID = -100XXXXXXXXXX
   ```

---

## 🐍 Step 3 — Python Setup

### Python install karo (agar nahi hai):
```bash
# Ubuntu/Linux
sudo apt install python3 python3-pip

# Windows
# python.org se download karo
```

### Dependencies install karo:
```bash
pip install -r requirements.txt
```

---

## ▶️ Step 4 — Bot Chalao

```bash
python bot.py
```

Terminal mein yeh dikhna chahiye:
```
🤖 APK Scanner Bot chal raha hai...
```

---

## 🌐 Step 5 — 24/7 Run Karne ke Liye (Optional)

### VPS pe run karna (recommended):
```bash
# Screen session mein chalao
screen -S apkbot
python bot.py
# Ctrl+A, D se detach karo
```

### Systemd service (Linux):
```bash
sudo nano /etc/systemd/system/apkbot.service
```
```ini
[Unit]
Description=APK Scanner Bot
After=network.target

[Service]
ExecStart=/usr/bin/python3 /path/to/bot.py
Restart=always

[Install]
WantedBy=multi-user.target
```
```bash
sudo systemctl enable apkbot
sudo systemctl start apkbot
```

---

## 🔧 Customization

### Aur malware hashes add karne ke liye (scanner.py):
```python
KNOWN_MALWARE_HASHES = {
    "sha256_hash_here": "Malware Name",
    # VirusTotal se hashes copy kar sakte ho
}
```

### Max file size change karna (bot.py):
```python
if doc.file_size > 50 * 1024 * 1024:  # 50MB → apna limit daalo
```

---

## 📊 Bot Kya Detect Karta Hai

| Check | Details |
|-------|---------|
| 🔑 Known Hashes | SHA256 database se match |
| 🔐 Permissions | 15+ dangerous Android permissions |
| 🧬 DEX Patterns | 12+ suspicious code signatures |
| 📦 Structure | Multiple DEX, hidden executables |
| 🎯 Risk Score | 0-100 automatic scoring |

---

## ⚠️ Important Notes

- Yeh bot **educational/security research** ke liye hai
- APK files temporarily download hoti hain, scan ke baad **delete** ho jaati hain
- Storage group mein sirf **metadata** aur **file** store hoti hai
- Kisi ke bhi APK ko bina unki marzi ke scan karna unethical hai
