# SnapDue

SnapDue runs in the Windows system tray. Use **Shift+S+D** to select a screen
region; OCR and Gemini extract an event, which is shown in the React calendar.

## Development

1. Install the Python dependencies with `pip install -r requirements.txt`.
2. Set `GEMINI_API_KEY` in `.env`.
3. In separate terminals, start the API and web app:

   ```powershell
   cd server
   npm install
   npm run dev
   ```

   ```powershell
   cd web
   npm install
   npm run dev
   ```

4. Start the tray app from the repository root with `python desktop\main.py`.
   The dashboard opens on `http://localhost:3000` by default; while developing,
   set `SNAPDUE_DASHBOARD=http://localhost:5173` to open Vite instead.

The Express API stores events in `data/events.json`. To bring forward events from
the legacy FastAPI/SQLite version, run `python desktop\migrate_events.py` once
before starting the API. The migration refuses to overwrite an existing JSON
store.

## Production

Build the web app with `npm run build` from `web`, then build and start the API
with `npm run build` and `npm start` from `server`. Express serves the built
React app and API on port 3000.
