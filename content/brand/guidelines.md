# Prept reel brand guidelines

For reels only. The ReelForge app's own screens follow `DESIGN.md`; the two are never mixed.
Colours and fonts below were read from prept.fyi on 2026-12-26; the dark reel palette is
the one used in `prototype/maya-flags/scene.html`.

## Fonts (in `content/brand/fonts/`, both OFL)

| Use | Font |
| --- | --- |
| Headlines, logo, big numbers | Fraunces, weight 500 to 600, tight tracking (-0.02em) |
| Body, labels, captions | IBM Plex Sans 400 / 500 / 600 |
| Small caps labels ("MOCK ROOM") | IBM Plex Sans 600, uppercase, 0.12em tracking |

## Colour

Dark is the default for reels (it matches the site's dark look and the Mock room call).

| Name | Dark reel | Light (site tokens) |
| --- | --- | --- |
| Background | `#101312` | `#F1F3F2` |
| Panel / surface | `#151918` | `#FAFBFA` |
| Tile | `#1C201F` | `#FFFFFF` |
| Line | `#2A302E` | `#D3DAD7` |
| Text | `#E7EDEA` | `#161A19` |
| Accent | mint `#5FBBA6` | deep green `#0B5D52` |
| Bad / red flag | `#D43D2F` (stamp), `#C0332F` (leave call) | `#A83A2C` |
| Good / green flag | `#1E8E6E` | `#3F6B34` |

One accent per frame. Red and green are for verdicts only, never decoration.
Corners are small (site uses 2 to 4 px; reel cards up to 14 px for the logo mark).

## Logo

White rounded square with a deep green Fraunces "P", then "prept" in lowercase Fraunces.
Top left at x 72, y 260 on a 1080x1920 frame. Always present, never animated.

## Safe area (1080x1920)

- Left margin 72, right margin 150 (platform buttons sit on the right).
- Nothing important above y 260 or below about y 1500 (caption and account bar).
- Minimum text size 40 px; headlines 80 px and up.

## Motion and pacing

- Speak in the first second; the payoff lands by second 3.
- A new picture or line at least every 2 seconds. No slow fades.
- On-screen words appear on the spoken word (word timings from whisper).
- Captions are burned in. Assume the sound is off.
- 15 to 30 seconds. End card: one line, "Try it free", "prept.fyi".

## Voice (how Prept writes)

- Plain, direct, a little dry. Short sentences. British spelling in app copy ("practise"
  as the verb), as on the site.
- Specific over grand: a figure, a quoted answer, a minute mark.
- Honest: say what the product does not do. No "guaranteed", no "land your dream job",
  no "10x".
- Never "comment X to get Y" bait. Asking a real question is fine.
- Hashtags: 4 or 5 on Instagram and TikTok, none or very few on LinkedIn.

## Maya

- Maya is the presenter. Real clips only: no generated or lip-synced video of her.
- Keep her to the opening seconds; the product carries the rest.
- Her cloned voice may narrate product parts (audio only).
- In a call layout she is the mint "M" tile, the candidate is on video.

## Honesty rules for product pictures

- Drawn product screens are marked "Sample". Names and numbers in them are made up.
- Never show Prept helping during a live interview or pressing Submit.
- Facts and prices come from `content/site.md`; check the date at its top.
