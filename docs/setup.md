# Setup

## Project structure

```
price-is-right/
├── backend/
│   ├── main.py              # FastAPI app, /scan endpoint, barcode lookup, pricing fallback
│   ├── vision/
│   │   ├── claude.py        # Anthropic claude-sonnet-4-6
│   │   ├── gemini.py        # Google gemini-2.5-flash
│   │   └── prompt.py        # Shared vision prompt
│   ├── pricing/
│   │   ├── ebay.py          # eBay Browse API
│   │   ├── discogs.py       # Discogs price suggestions + marketplace stats
│   │   ├── tcg.py           # JustTCG (Pokémon, MTG, Yu-Gi-Oh!, Lorcana, One Piece, Digimon)
│   │   └── utils.py         # IQR outlier filter
│   ├── tts/
│   │   └── elevenlabs.py    # ElevenLabs TTS → MP3
│   ├── test_scan.py         # CLI test script
│   ├── .env.example
│   └── requirements.txt
├── frontend/
│   └── meta-wearables-dat-ios/
│       └── samples/CameraAccess/   ← SwiftUI iOS app
└── test_ui.html             # Browser test UI (no build step)
```

## Supabase

### Schema

```sql
create table public.users (
  id         uuid primary key default gen_random_uuid(),
  email      text not null,
  created_at timestamptz default now()
);

create table public.scans (
  id              uuid primary key default gen_random_uuid(),
  user_id         uuid references public.users(id),
  created_at      timestamptz default now(),
  image_url       text,
  category        text,
  brand           text,
  condition       text,
  verdict         text,
  vision_provider text,
  confidence      float
);

create table public.pricing_results (
  id           uuid primary key default gen_random_uuid(),
  scan_id      uuid references public.scans(id),
  source       text,
  price_low    float,
  price_high   float,
  price_median float,
  item_count   int
);
```

### Storage bucket

Create a public bucket named `scan-images` in the Supabase dashboard. It doesn't need a MIME type restriction.

### Realtime

Run once in the Supabase SQL editor:

```sql
alter publication supabase_realtime add table public.scans;
```

### Row-level security

RLS is enabled on all three tables. The backend uses the service role key, which bypasses RLS. The iOS app uses the anon key, with policies that let users read and write only their own rows.

## Environment variables

| Variable | Used by | Description |
|---|---|---|
| `VISION_PROVIDER` | backend | `claude` or `gemini` |
| `ANTHROPIC_API_KEY` | backend | Required when `VISION_PROVIDER=claude` |
| `GOOGLE_API_KEY` | backend | Required when `VISION_PROVIDER=gemini` |
| `EBAY_CLIENT_ID` | backend | eBay Developer app Client ID |
| `EBAY_CLIENT_SECRET` | backend | eBay Developer app Cert ID |
| `DISCOGS_TOKEN` | backend | Discogs personal access token (vinyl, CD and cassette lookups) |
| `JUSTTCG_API_KEY` | backend | JustTCG API key (trading card lookups) |
| `ELEVENLABS_API_KEY` | backend | ElevenLabs API key for TTS |
| `SUPABASE_URL` | backend | Project URL from the Supabase dashboard |
| `SUPABASE_SERVICE_KEY` | backend | Service role key (bypasses RLS) |
| `SUPABASE_ANON_KEY` | iOS app | Anon/public key |

Copy `.env.example` to `.env` and fill in your values:

```bash
cp .env.example .env
```

## Run the backend

```bash
cd backend
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

The server runs at `http://localhost:8000`. Open `/docs` for the Swagger UI.

## iOS app (requires a Mac and a physical iPhone)

1. Open `frontend/meta-wearables-dat-ios/samples/CameraAccess/CameraAccess.xcodeproj` in Xcode.
2. Set your Apple Developer Team in Signing & Capabilities.
3. Change the Bundle ID to something unique (e.g. `com.yourname.CameraAccess`).
4. Start the backend and an ngrok tunnel:

   ```bash
   # Terminal 1
   uvicorn main:app --reload
   # Terminal 2
   ngrok http 8000
   ```

5. Set `baseURL` in `CameraAccess/Services/PricingService.swift` to the ngrok URL.
6. Build and run on a physical iPhone. Allow microphone and speech recognition access when asked.
7. Put on the Ray-Ban glasses (unfolded) and wait for them to connect.
8. Once the stream is live, say "computa how much is this worth" to scan an item.

### How the wake phrase is wired up

- `Speech.framework` is linked to the CameraAccess target. `Info.plist` declares `NSMicrophoneUsageDescription` and `NSSpeechRecognitionUsageDescription`.
- `AudioSessionManager` sets the audio session to `.playAndRecord` with `.defaultToSpeaker`, `.allowBluetooth` and `.allowBluetoothA2DP`. That lets the app listen through the glasses mic while playing the verdict through the glasses speaker.
- `SpeechRecognitionManager` feeds the `AVAudioEngine` mic input into `SFSpeechRecognizer` and checks partial transcripts for the trigger phrases. Whatever you said before the phrase is saved as `context`.
- `StreamSessionViewModel` starts listening when the camera stream reaches `.streaming`. It pauses listening while a scan is running and resumes when you dismiss the verdict.

## Testing without glasses

`test_ui.html` and `test_scan.py` send the same request as the iOS app, for working on the backend.

### Option A: test_ui.html (browser, recommended)

Open `test_ui.html` directly in Chrome or Edge. It doesn't need a server, npm or any installs.

1. Make sure the backend is running on `http://localhost:8000`.
2. Open `test_ui.html` by double-clicking it or dragging it into your browser.
3. Select any JPEG or PNG of an item.
4. Click **Scan Item**.

### Option B: test_scan.py (terminal)

```bash
cd backend
python test_scan.py path/to/image.jpg
python test_scan.py path/to/image.jpg your-user-uuid-here   # with an explicit user ID
```

It prints the full JSON response. If the backend isn't running, it exits with an error message saying so.
