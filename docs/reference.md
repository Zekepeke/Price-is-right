# Reference

## `POST /scan`

**Request body:**

```json
{
  "image_base64": "<base64-encoded JPEG>",
  "user_id": "<uuid or null>",
  "context": "<what the user said before the wake phrase, or null>"
}
```

**Response:**

```json
{
  "scan_id": "uuid",
  "item": {
    "category": "vinyl record",
    "brand": "The Beatles",
    "condition": "good",
    "pricing_source": "discogs",
    "search_query": "Beatles Abbey Road vinyl",
    "confidence": 0.92
  },
  "pricing": {
    "low": 8.99,
    "high": 45.00,
    "median": 18.50,
    "count": 10,
    "requested_source": "discogs",
    "actual_source": "discogs",
    "used_fallback": false
  },
  "verdict": "Sells for $9–$45, typically around $18",
  "image_url": "https://your-project.supabase.co/storage/v1/object/public/scan-images/uuid.jpg",
  "audio": { "data": "<base64 MP3>", "content_type": "audio/mpeg" },
  "net_profit": 11.05
}
```

- `verdict` is `"No pricing data found"` when no source returns listings.
- `audio` is `null` if ElevenLabs fails. The rest of the response comes back as usual.
- `net_profit` is `median − 13.25% fees − $5 shipping`.

## Vision providers

| Provider | Model | Notes |
|---|---|---|
| Claude (Anthropic) | `claude-sonnet-4-6` | Strong brand recognition and condition grading |
| Gemini (Google) | `gemini-2.5-flash` | Fast and cost-effective for high-volume scanning |

Both return the same response shape. Switch between them by changing `VISION_PROVIDER` in `.env`. The selected provider also handles barcode detection before identification.

## Pricing sources

The vision model tags each item with a `pricing_source`, and the backend sends the query to the matching API. Every source returns the same `{low, high, median, count}` shape. If Discogs or JustTCG returns nothing, the backend retries on eBay.

| Source | Used for | Auth | Notes |
| --- | --- | --- | --- |
| eBay Browse | General items (clothing, electronics, housewares, toys, books) | OAuth2 client credentials | Current fixed-price listings (asking prices, not sold prices), with IQR outlier filtering. |
| Discogs | Vinyl, CDs, cassettes | Personal access token | Uses price suggestions by grade (Good → low, VG/VG+ → median, NM/Mint → high), and falls back to the marketplace's lowest price. |
| JustTCG | Pokémon, MTG, Yu-Gi-Oh!, Lorcana, One Piece, Digimon cards | API key | Collects every variant's price, then applies the IQR filter. |

### Barcode lookup

Before identifying the item, the backend asks the vision model for a barcode or ISBN. If it finds one, it tries Open Food Facts, then Open Library, then UPCitemdb, and prices the matched product on eBay.

## Roadmap

- [x] Claude and Gemini vision item identification
- [x] eBay, Discogs and trading card pricing
- [x] Supabase persistence and image storage
- [x] Browser and CLI test tools (test_ui.html + test_scan.py)
- [x] SwiftUI iOS app with Meta Wearables SDK and live glasses stream
- [x] Wake phrase detection and photo capture
- [x] ElevenLabs verdict through the glasses speaker
- [x] Net profit calculator (after eBay fees)
- [x] Voice-activated context narrowing
- [x] Barcode lookup before vision identification
- [x] IQR outlier filtering on prices
- [ ] eBay Marketplace Insights API for sold data
- [ ] Poshmark / Mercari pricing sources
- [ ] Price history trends (not just current listings)
- [ ] Hosted backend instead of an ngrok tunnel
