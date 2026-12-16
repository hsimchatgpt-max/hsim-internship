# Video Editing Guide (Claude ke liye)

Ye file Claude ke cloud sessions ke liye hai, jo Chandigarh Talks aur HSIM ki videos aur reels edit karte hain.
Kaam shuru karne se pehle poori file padho. Isme koi API key ya password nahi hai, wo environment settings mein save hain.

---

## 1. Kaam ka tarika (workflow)

1. **Brand confirm karo.** File ke naam mein `CT_` ho to Chandigarh Talks, `HSIM_` ho to HSIM. Naam se pata na chale to user se poochho.
2. **Video lo.** User video ko chat mein upload karega (`/mnt/user-data/uploads/...`). YouTube se download is environment se nahi hota, kyunki YouTube "Sign in to confirm you're not a bot" bol ke block kar deta hai.
3. **Clips chuno.** Transcript ho to usse 25-30 sec ke engaging moments chuno. Har clip ke liye timestamp, hook text aur reason do.
4. **Edit karo:** ffmpeg (aur zaroorat ho to Remotion) se. Neeche ka recipe dekho.
5. **Check karo.** Har reel ka ek frame nikaal ke dekho ki text, logo aur layout theek hain.
6. **Bhejo.** Reels ko zip karke `SendUserFile` se bhejo, aur 1-2 reels preview ke liye alag se.

---

## 2. Brand kit

### Chandigarh Talks (CT)
- **Colors:** Navy `#0B1F4A` (primary), Amber Gold `#F5B400` (accent), Stone Beige `#D8C9B6`, Stone Grey `#9C968C`, Off White `#F7F8FA`
- **Font:** Montserrat Bold (Google Fonts). Hindi text ke liye Baloo 2 / Mukta.
- **Logo files** (transparent PNG, 2400px). Drive folder `logo-vector/PNG-preview` (folder ID `1UqQp26s9d7O6KXlV_8Lzi2IQIi6mZCfa`):

| File | Drive file ID | Kab use karein |
|---|---|---|
| ChandigarhTalks_FullColour_Light.png | `1Fe9O_n9R1gnq8QCmZ9IY0IbmeKzY3Agl` | Light background, end card |
| ChandigarhTalks_FullColour_OnNavy.png | `1v_5zfcUS4GZYhy-0FBQjB4JJZZfaCpT5` | Navy background |
| ChandigarhTalks_OneColour_White.png | `1lo6DQEd7CZ53m6Ugxl6eNSL69_5ymNkZ` | Video ke upar watermark |
| ChandigarhTalks_OneColour_Black.png | `1LOdPIntF5xu4J_xiLJQ3kpafmJEPdIgl` | Safed background par ek rang |
| ChandigarhTalks_Emblem_FullColour.png | `1aWEw31VaBg8cM5bzlpCRaaajsgyFCWnI` | Chhota icon / intro animation |
| ChandigarhTalks_AppIcon.png | `1YHsuj3pvxCrvrZrwHpVVzJiHwTlMOrWl` | End screen, profile |

- Brand board (reference image): `1BeK1fvaq9hk4LmTM-mGWozmz7vsNXlRT`
- SVG / PDF / EPS bhi isi `logo-vector` folder mein hain (folder ID `1IDUqHXRvJwA8H7dKse0rNPdQB2Hdd7aW`).

### HSIM (Hindustan School of Internet Marketing)
- **Logo:** sirf ek WhatsApp JPEG hai (640x640, safed background), file ID `1cU1K65QNR_mYzQFbFTh-xLeK3663i4bB`.
- **Background hatana:** `colorkey=0xFFFFFF:0.10:0.10` lagao, phir `crop=600:285:20:180`. Safed background par theek dikhta hai, dark background par tagline padhi nahi jaati.
- **Reels mein:** logo ko chhote safed rounded box mein rakho.
- **Colors** (logo se): blue `#1E73BE` approx, pink/magenta `#D6336C` approx.
- HD logo (PNG/SVG) mile to is file mein update kar dena.

**Rule:** jis brand ki video ho, sirf usi ka logo aur colors use karo. Dono brand kabhi mix mat karo.

---

## 3. Assets: Google Drive

Google Drive connector se use karo: `search_files`, `download_file_content`. Download hui files tool-results folder mein save hoti hain, base64 context mein nahi aata. 4K video bhi chal jaati hai.

**Main folder:** "Editing resources", ID `12OSWMvxSKfCQRn34MFIQpQOOd4xDnC-p`

| Folder | ID | Kya hai |
|---|---|---|
| ALL SOUND EFFECTS | `1mXoHD2CSU10Lr2IZ02PtKbJgoE30Lq5K` | 40+ SFX: whoosh, vine boom, riser, hit, low boom, camera flash, keyboard, paper, ding, zoom, meme sounds |
| Overlays | `1-lr3yc4PCQeLZt7D5EokhfLeJd6riL3U` | Light leaks, film burns, glitch, smoke, snow, paper transitions + sub-folders (pARTICLES, Overlays, professional tansition, external overlays, 28FREE_BURNS) |
| motion pngs | `1GG1KOkRCjMiBMJrjbCiCKMIOPNH0oMoN` | Animated icons: Brain, Home, Clock, Currency, Team, School, Map, Handshake, Internet, Boss, Battery, Calendar, Broken Heart |
| motion bg | `1NwWp30VuBCd5PP9EbL_hhDTJTM1RLqCf` | Animated backgrounds: grid, abstract, glitch, gradients, patterns |
| Mr. Grow PNGs | `1d92QJcY0ZGoj5rLUoWj_1BBFljvyptd7` | Emoji, icons, social logos, pointing hand, crown |
| Rishi resources | `1LIdzuyX-dHec_Qdj2TVtviDlEgnUmdVs` | Upar wale folders ki zip copies, **skip karo** |
| music | (abhi bana nahi) | YouTube Audio Library ke tracks. Naam ke aage mood likha hoga: `funny_`, `happy_`, `inspire_`, `sad_`, `drama_` |

**Dhyan rakho:**
- Overlays ka background kaala hai. Inhe `blend=all_mode=screen` se lagao.
- "Mr. Grow PNGs" mein YouTubers ke chehre hain (Sourav Joshi, Flying Beast, MrBeast, Thugesh). Ye **use mat karo** jab tak user khud na bole.
- Jin overlays ke naam mein `y2mate` hai, wo YouTube se rip kiye hue hain, inpe claim aa sakta hai. "Free", "Royalty Free" ya "pexels" wale safe hain.
- Drive file "not found" aaye to user se kaho ki folder ko connected account ke saath **Viewer** share kare.

---

## 4. APIs (keys environment mein save hain)

| Service | Kaise use karein | Key kahan hai | Hosts |
|---|---|---|---|
| **Pixabay** (videos + photos) | `https://pixabay.com/api/videos/?key=$PIXABAY_API_KEY&q=...` (photos: `/api/?key=...`) | env var `PIXABAY_API_KEY` | pixabay.com, cdn.pixabay.com |
| **Unsplash** (HD photos) | `https://api.unsplash.com/search/photos?client_id=$UNSPLASH_ACCESS_KEY&query=...` | env var `UNSPLASH_ACCESS_KEY` | api.unsplash.com, images.unsplash.com |
| **GIPHY** (memes/GIFs) | `https://api.giphy.com/v1/gifs/search?api_key=$GIPHY_API_KEY&q=...`, MP4 version `images.original.mp4` se lo | env var `GIPHY_API_KEY` | api.giphy.com, i.giphy.com |
| **Freesound** (SFX) | `https://freesound.org/apiv2/search/text/?query=...&filter=license:"Creative Commons 0"&fields=id,name,license,previews`. Key proxy khud lagata hai, header mat daalo | Network secret (header `Authorization: Token ...`) | freesound.org, cdn.freesound.org |
| **Iconify** (icons, bina key) | `https://api.iconify.design/<set>/<icon>.svg` | koi key nahi | api.iconify.design |
| **Google Fonts** (bina key) | fonts.gstatic.com se .ttf download | koi key nahi | fonts.gstatic.com |
| **Whisper** (auto-captions, bina key) | Hugging Face se model (faster-whisper) | koi key nahi | huggingface.co |

- **Pexels:** nayi API keys band hain (paused), isliye use nahi ho raha.
- Env var khaali mile to session naya nahi hai. User se naya session shuru karne ko kaho.

---

## 5. License rules

- **Freesound:** default sirf **CC0**. CC-BY mile to credit description mein do. **NC (non-commercial) kabhi nahi.**
- **Music:** sirf YouTube Audio Library ke "Attribution not required" tracks. Bollywood gaane ya Instagram trending audio nahi.
- **Copyrighted gaane** (podcast mein guest ne gaaye cover): original track peeche mat daalo, caption mein "Cover" aur original artist likho.
- **Movie/TV meme clips:** maximum 1-2 second.
- Gaali / abusive word ho to beep ya mute karo.

---

## 6. Reel recipe (ffmpeg)

**Format:** 1080x1920, 25fps, H.264 CRF 20, AAC 160k, `+faststart`.

**Layout** (landscape podcast se vertical reel):
- Background: video ko 9:16 mein crop karke blur karo (`boxblur=30:3`) aur halka dark karo (`eq=brightness=-0.15`).
- Beech mein: original video full width (letterbox bars pehle crop kar do).
- Upar (~y=400): hook text, 2 lines tak.
- Neeche: brand tag / logo.

```bash
ffmpeg -ss START -i IN.mp4 -t DUR -filter_complex \
"[0:v:0]crop=W:H:0:Y,split[a][b];\
[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:3,eq=brightness=-0.15[bg];\
[b]scale=1080:-2:flags=lanczos[fg];\
[bg][fg]overlay=0:(H-h)/2,ass=hook.ass,fps=25[v];\
[0:a:0]afade=t=in:d=0.3,afade=t=out:st=DUR-0.5:d=0.5[au]" \
-map "[v]" -map "[au]" -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart OUT.mp4
```

**Text (ASS subtitles):**
- `PlayResX: 1080`, `PlayResY: 1920`.
- Hindi ke liye libass sahi shaping karta hai. `drawtext` Hindi ki matras tod deta hai, use mat karo.
- Hook style: font bold, size ~76, outline 7, `Alignment 8`, `MarginV 400`.
- Emoji video par pixel jaise dikhte hain (Unifont). Emoji ko hook text mein mat daalo, ya Twemoji/Noto PNG overlay karo.

**Gotchas:**
- Uploaded MP4 mein ek extra video stream (cover art) ho sakti hai. Hamesha `[0:v:0]` use karo, aur `-map` se filter output lo.
- Ek frame save karne ke liye `-frames:v 1 -update 1` lagao.

**Professional edit ke liye aur kya lagana hai:**
- Word-by-word captions (Whisper timestamps se)
- Punchline par zoom-in + `Low Boom` / `vine boom` SFX
- B-roll cutaway 2-3 sec (Pixabay/Unsplash)
- Topic ke hisaab se motion png
- Light leak / whoosh transition
- Brand ke rang wala end card, logo ke saath

---

## 7. Pichhla kaam (reference)

- **Abhishek (Haryanvi creator) podcast, Chandigarh Talks:** 13 reels bani thi, 1080x1920, hook text ke saath. Source sirf 360p tha. Original HD mile to dobara banana.
- **Clip ideas wale transcripts:** Punjab De Sher (CCL cricket) aur Eric (Osho / guitar / Kishore Kumar) podcast. Inki video files abhi tak nahi mili.

---

## 8. Baaki kaam (TODO)

- [ ] Drive mein `music` folder (YouTube Audio Library, mood ke hisaab se)
- [ ] HSIM ka HD logo (PNG transparent / SVG)
- [ ] 3-4 reference reels (editing style ke liye)
- [ ] Optional: Indian meme clips (`memes`), intro/outro (`intro`), Lottie animations (`lottie`)
