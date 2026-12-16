<p align="center">
  <a href="https://t.me/spidy-bots">
    <img src="https://img.shields.io/badge/SPIDY-BOTS-303030?style=for-the-badge&logo=telegram&logoColor=white"/>
  </a>
</p>

<h1 align="center">
  <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=900&size=30&pause=1000&center=true&vCenter=true&multiline=true&repeat=true&width=500&lines=TXT+EXTRACTOR;Extract+content+from+multiple+edtech+apps;Click+%2Fstart+to+begin"/>
</h1>

---

### ⚙️ Features
- Extracts Txt from **AppxV2 & AppxV3** platforms
- Supports **Khan GS**, **ClassPlus**, and **PW (PhysicsWallah)**
- Token-based and login-based extraction supported
- Clean UI with Telegram buttons (use `/start` to begin)
- Admin-only premium controls available in `modules/`

---

### 🚀 How to Use
Just send `/start` — all features are handled via buttons.

---

### 📸 Screenshots
<p align="center">
  <img src="img/1.jpg" width="45%"/>
  <img src="img/2.jpg" width="45%"/><br>
  <img src="img/3.jpg" width="45%"/>
  <img src="img/4.jpg" width="45%"/><br>
  <img src="img/5.jpg" width="45%"/>
  <img src="img/6.jpg" width="45%"/>
</p>

---
### 🔑 Environment Variables
Copy `.env.example` to `.env` (or set them on your host). The bot refuses to start if a required one is missing.

| Variable | Required | Meaning |
|---|---|---|
| `API_ID`, `API_HASH` | yes | from https://my.telegram.org |
| `BOT_TOKEN` | yes | from @BotFather |
| `OWNER_ID` | yes | your Telegram user ID |
| `MONGO_URL` | yes | MongoDB connection URI (premium plans) |
| `SUDO_USERS` | no | extra admin IDs, space or comma separated |
| `CHANNEL_ID` | no | force-subscribe channel (`-100...`); empty = disabled |
| `LOG_CHANNEL`, `PREMIUM_LOGS` | no | admin log channels (no tokens/passwords are ever logged) |
| `PREMIUM_REQUIRED` | no | `true` (default) = only premium/sudo users can extract |
| `ENABLE_SHELL` | no | `true` enables owner-only `/eval` and `/sh` (remote code execution) |

Admin commands (sudo): `/add_premium <id> <1 day|1 hour|1 min|1 month|1 year>`, `/remove_premium <id>`, `/chk_premium <id>`. Users: `/myplan`. Send `/cancel` during any question to abort.

---
### ☁️ Deploy to Render
[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/Popeye68/TXT-EXTRACTOR)

### ☁️ Deploy to Heroku (Manual)
```bash
1. Fork this repo
2. Create a new Heroku app
3. Set buildpacks: heroku/python
4. Add env variables: API_ID, API_HASH, BOT_TOKEN, etc.
5. Deploy your app and scale worker to 1
```

---

### 🖥️ VPS Installation
```bash
sudo apt update && sudo apt install git python3-pip -y
git clone https://github.com/Popeye68/TXT-EXTRACTOR
cd TXT-EXTRACTOR
pip3 install -r requirements.txt

# Set your API credentials
export API_ID=123456
export API_HASH=your_api_hash
export BOT_TOKEN=your_bot_token

# Run the bot
python3 main.py
```

---

### 🔧 Customize Freely
Feel free to **fork this repo**, add your own tweaks, and build your own version.

---

### ⭐ GitHub Buttons

<p align="center">
  <a href="https://github.com/Popeye68/TXT-EXTRACTOR/stargazers">
    <img src="https://img.shields.io/github/stars/Popeye68/TXT-EXTRACTOR.svg?style=for-the-badge&label=Stars&logo=github" />
  </a>
  <a href="https://github.com/Popeye68/TXT-EXTRACTOR/network/members">
    <img src="https://img.shields.io/github/forks/Popeye68/TXT-EXTRACTOR.svg?style=for-the-badge&label=Forks&logo=github" />
  </a>
</p>




---

<p align="center">
  Made with ❤️ by <a href="https://t.me/spidy_bots">Spidy</a>
</p>
