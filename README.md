# Kisan Kural

Voice-first assistant for smallholder farmers in rural Tamil Nadu, Maharashtra, and Bihar. Farmers pick a language by speaking or tapping (Tamil, Marathi, Hindi, or Bhojpuri), ask questions out loud about crop diseases, mandi prices, weather, or reminders, and hear short spoken answers alongside large high-contrast text.

## One-line run command

```bash
docker compose up
```

No `.env` file or API keys are required. When API keys are blank, Kisan Kural serves bundled demo mandi/weather data and falls back to the browser's Web Speech API with an on-screen notice.

Open [http://localhost:3000](http://localhost:3000) in your browser.

---

## Setup steps

### Option 1: Docker (recommended)

1. Clone the repository:
   ```bash
   git clone https://github.com/Nithish-1622/Kisan-Kural.git
   cd Kisan-Kural
   ```
2. (Optional) Copy `.env.example` to `.env` if you want to plug in live API keys:
   ```bash
   cp .env.example .env
   ```
3. Start both services (`backend` on internal port `8000`, `frontend` nginx on port `3000` proxying `/api` to `backend`):
   ```bash
   docker compose up
   ```
4. Visit `http://localhost:3000`.

### Option 2: Local development (without Docker)

**Backend (Django + DRF + SQLite):**
```bash
cd backend
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 8000
```

**Frontend (React + Vite):**
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:3000` (Vite proxies `/api` to `http://localhost:8000`).

---

## Environment variables

See [`.env.example`](.env.example). Every setting has a safe default in [`backend/kisankural/settings.py`](backend/kisankural/settings.py).

| Variable | Default | Purpose |
| --- | --- | --- |
| `DJANGO_SECRET_KEY` | dev default in code | Django cryptographic secret key (`change-me` in `.env.example`) |
| `DEBUG` | `0` (`1` in compose/example) | Django debug mode |
| `ALLOWED_HOSTS` | `localhost` | Comma-separated allowed hostnames |
| `SARVAM_API_KEY` | *(blank)* | Server-only Sarvam AI key for STT/TTS (never sent to browser; blank falls back to Web Speech API) |
| `WEATHER_API_KEY` | *(blank)* | OpenWeatherMap API key (blank returns demo weather for 6 districts) |
| `MANDI_API_KEY` | *(blank)* | data.gov.in Agmarknet API key (blank returns demo prices for 6 districts) |
| `VISION_API_KEY` | *(blank)* | Optional Gemini Vision key for leaf photo symptom extraction (blank saves photo and uses farmer's words) |

---

## Demo script

Walk through all flows from `http://localhost:3000`:

1. **Home & language selection:** On first open, `http://localhost:3000` shows the Kisan Kural home screen and asks for a language. Tap **தமிழ் (Tamil)** (or tap the top-right language button to open the full Language screen and speak `"Tamil"` / `"Marathi"` / `"Hindi"` / `"Bhojpuri"`). Selecting **Bhojpuri** displays a note that Hindi speech and voice are used.
2. **Crop disease (voice or sample):** Tap the giant pulsing microphone (or open **Demo** -> tap `"தக்காளி இலையில் மஞ்சள் புள்ளி இருக்கு"`, or attach a leaf photo + speak). The Answer screen speaks and displays the likely cause (early blight), a low-cost local remedy, what to check next, the pesticide label & agriculture officer reminder, and a closing question.
3. **Mandi prices:** Ask `"Coimbatore tomato விலை என்ன?"` (or select from Demo). The reply lists the 3 nearest demo mandis with today's price per quintal and marks it as demo data.
4. **Weather:** Ask `"Coimbatore மழை வருமா?"`. Returns a 2-day plain forecast and a severe rain/heat alert when triggered.
5. **Reminders & callback:** Ask `"Naalaikku kaalaila sayaan spray-a gnabagapaduthunga"`. Saves the reminder for tomorrow 7:00 AM, speaks the confirmation, offers a callback, and lists it on the **Reminders** screen with a Delete button.
6. **Low confidence & corrections:** Sending a low-confidence transcript (`< 0.6`) triggers a read-back (`"நீங்க இது தான் கேட்டீங்களா?"`) with Yes/No buttons; two failed attempts offer a 2-hour callback ticket. Saying `"thappu"` or tapping **Wrong topic** saves a `Correction` so future matching phrases route to the corrected topic first.
7. **Safety escalation:** Mentioning pesticide poisoning symptoms (`"Marundhu kudichu vaanthi varudhu"`) or total crop loss triggers the Kisan Call Center (`1800-180-1551`) and `108` emergency banner and speaks it aloud.

---

## Running tests

**Backend (Django):**
```bash
cd backend
python manage.py test
```

**Frontend (Vitest + React Testing Library):**
```bash
cd frontend
npm test
```

---

## API endpoints

- `GET /api/health` — service and integration status (never exposes keys)
- `POST /api/query` — classify transcript/photo, run safety/confidence checks, return spoken + text answer
- `POST /api/speech/stt` — Sarvam STT proxy (returns `{fallback: true}` when unavailable)
- `POST /api/speech/tts` — Sarvam TTS proxy
- `GET /api/mandi-prices?crop=tomato&district=Coimbatore` — 3 nearest mandis per quintal
- `GET /api/weather?district=Coimbatore` — 2-day forecast + severe rain/heat alerts
- `GET /api/reminders`, `POST /api/reminders`, `DELETE /api/reminders/<id>` — reminder management
- `POST /api/corrections` — save phrase-to-intent correction
- `POST /api/callback`, `GET /api/callback` — create/list callback tickets
