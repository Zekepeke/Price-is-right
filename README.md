# Price is Right Glasses

![Swift](https://img.shields.io/badge/Swift-5-F05138?logo=swift&logoColor=white)
![SwiftUI](https://img.shields.io/badge/SwiftUI-iOS-0D96F6?logo=swift&logoColor=white)
![Meta Wearables DAT](https://img.shields.io/badge/Meta%20Wearables-DAT%20SDK-0467DF?logo=meta&logoColor=white)
![Apple Speech](https://img.shields.io/badge/Apple-Speech%20framework-000000?logo=apple&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)
![Claude](https://img.shields.io/badge/Claude-Sonnet%204.6-D97757?logo=anthropic&logoColor=white)
![Gemini](https://img.shields.io/badge/Gemini-2.5%20Flash-8E75B2?logo=googlegemini&logoColor=white)
![ElevenLabs](https://img.shields.io/badge/ElevenLabs-TTS-000000)
![Supabase](https://img.shields.io/badge/Supabase-Postgres%20%2B%20Storage-3FCF8E?logo=supabase&logoColor=white)
![Pricing APIs](https://img.shields.io/badge/pricing-eBay%20·%20Discogs%20·%20JustTCG-orange)

Hands-free resale pricing for Meta Ray-Ban glasses. Look at a thrift-store find and say "computa, how much is this worth?", and a few seconds later the glasses tell you what it sells for.

The glasses take a photo, and a vision model identifies the item and its condition. The backend then chooses the right price source for that kind of item (eBay for general goods, Discogs for records, JustTCG for trading cards) and pulls current sold prices. The speaker reads out the typical price and what you'd net after fees, and the same result shows up on your iPhone.

## Demo

<!-- TODO: replace with the demo video (drag the .mov into GitHub's README editor to get a user-attachments URL) -->

https://github.com/user-attachments/assets/DEMO-VIDEO-PLACEHOLDER

_Placeholder caption: scanning an item hands-free, from the wake phrase to the spoken verdict._

1. Look at an item and say **"computa how much is this worth"**. You can say something first to narrow the search, for example _"it's a first edition, computa how much is this worth"_.
2. The glasses take a photo and stream it to the iPhone app over Bluetooth.
3. The backend checks the photo for a barcode, then has Claude or Gemini identify the item, brand and condition.
4. The vision model also picks a pricing source, and the backend fetches current prices from it.
5. The glasses speaker reads the verdict aloud, and a verdict card shows the price range, the median and the estimated profit.

<table>
  <tr>
    <td><img src="docs/readme/placeholder-verdict-card.png" width="300" alt="Placeholder: verdict card on iPhone"></td>
    <td><img src="docs/readme/placeholder-glasses-pov.gif" width="300" alt="Placeholder: point-of-view capture from the glasses"></td>
  </tr>
  <tr>
    <td align="center">Placeholder: verdict card on iPhone</td>
    <td align="center">Placeholder: glasses POV capture</td>
  </tr>
</table>

## System Architecture

<p align="center">
  <img src="docs/readme/architecture.png" width="800" alt="Architecture: the glasses microphone feeds an on-device wake listener on the iPhone; when the phrase is heard the app captures a JPEG from the glasses camera and posts it to the FastAPI backend, which checks for a barcode, identifies the item with Claude or Gemini, looks up prices on eBay, Discogs or JustTCG, saves the scan to Supabase, and returns a verdict with ElevenLabs audio that plays through the glasses speaker">
</p>

_How a spoken question becomes a spoken price: glasses → iPhone → backend → pricing APIs → glasses speaker._

- **iPhone:** Listens for the wake phrase on-device through the glasses' mic, then takes a photo with the glasses and sends `POST /scan` (the JPEG plus anything you said before the phrase) to a FastAPI backend behind ngrok.
- **Backend:** Looks for a barcode first and checks it against product databases. Otherwise, Claude or Gemini identifies the item and picks a pricing source: Discogs, JustTCG, or eBay as the fallback. Outlier prices are dropped before working out the low, high and median.
- **Response:** ElevenLabs turns the verdict into speech, and the scan is saved to Supabase. The app gets the verdict and a base64 MP3 in one response, plays it through the glasses speaker, and starts listening again.

## Project Tradeoffs

- **The wake phrase is matched against a transcript, not detected by a wake-word model.** Third-party apps can't use the glasses' "Hey Meta" assistant, so the iPhone runs Apple's `SFSpeechRecognizer` and checks partial transcripts for a short list of phrases, including "computer how much" because the recognizer often mishears "computa". It needs no extra dependency and runs on the phone. The catch is that iOS recognition sessions aren't designed to run forever. The app restarts the session every 12 seconds to clear old text, restarts it whenever iOS ends it, and has a 30-second watchdog that restarts it if no transcript comes in.
- **The app takes a still photo instead of grabbing a video frame.** The live stream is compressed to fit Bluetooth bandwidth, so the app asks the glasses for a separate JPEG. The image is better for identifying the item, at the cost of a short wait for capture.
- **The vision model decides where to look up prices.** One call returns the item and the pricing source, which keeps latency down and avoids a separate classifier. A wrong guess costs one failed lookup, because the backend falls back to eBay.
- **The profit figure is a rough estimate.** It assumes eBay's ~13.25% final value fee and $5 for shipping. It doesn't account for the item's category, weight or what you paid for it.

## Setup

You'll need Python 3 (developed on 3.13), a Supabase project with a public `scan-images` bucket, and API keys for eBay, ElevenLabs, and Claude or Gemini. The iOS app also needs a Mac with Xcode, a physical iPhone, and Meta Ray-Ban glasses with Developer Mode turned on in the Meta AI app. [docs/setup.md](docs/setup.md) has the database schema and the full list of variables.

### 1. Backend

```bash
cd backend
cp .env.example .env          # fill in your keys
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload     # http://localhost:8000/docs
```

### 2. Tunnel

```bash
ngrok http 8000
```

Set `baseURL` in `CameraAccess/Services/PricingService.swift` to the ngrok URL.

### 3. iOS app

1. Open `frontend/meta-wearables-dat-ios/samples/CameraAccess/CameraAccess.xcodeproj`.
2. Set your signing team and a unique Bundle ID, then run the app on your iPhone.
3. Allow microphone and speech recognition access when asked.
4. Put on the glasses and wait for the stream to start, then say **"computa how much is this worth"**.

**No glasses?** With the backend running, open `test_ui.html` in a browser, or run `python backend/test_scan.py path/to/image.jpg`.

## Further docs

- [Reference](docs/reference.md): `/scan` API, vision providers, pricing sources, roadmap
