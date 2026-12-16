import html
rows = [
("17 Dec","Guru","Reel","Google Maps par upar kaise aayein","Chandigarh mein 'cafe near me' search karte ho to pehla wala upar kaise aata hai?"),
("18 Dec","Shukra","Reel","Trainer ki 30 sec ki tip (session ka clip)","[Trainer ki ek tip]"),
("19 Dec","Shani","Poll","Pehle kya seekhein: SEO, Ads, Social media ya AI","Digital marketing mein sabse pehle kya seekhna chahiye?"),
("20 Dec","Ravi","Carousel","HSIM Chandigarh kaun hain (Karnal ki nayi branch)","HSIM Chandigarh: kaun hain hum?"),
("21 Dec","Som","Reel","SEO ke 3 hisse","Aapka blog Google par kyun nahi dikhta?"),
("22 Dec","Mangal","Carousel","Digital marketing ke 5 free tools","Digital marketing seekhne ke 5 free tools"),
("23 Dec","Budh","Reel","Digital marketing ke 3 jhooth","Digital marketing matlab sirf Instagram chalana?"),
("24 Dec","Guru","Carousel","Local business ke liye Instagram bio checklist","Chandigarh ka dukaandaar ho? Bio mein ye 4 cheezein rakho"),
("25 Dec","Shukra","Poster","Merry Christmas","HSIM Chandigarh ki taraf se Christmas ki shubhkamnayein"),
("26 Dec","Shani","Quiz","Myth ya Fact","Click ke baad ka page bhi ad ki quality ka hissa hai?"),
("27 Dec","Ravi","Carousel","Is hafte ke 3 sabak","Is hafte ke 3 sabak: SEO, tools aur jhooth"),
("28 Dec","Som","Reel","Google Ads kaise kaam karta hai","Jo sabse zyada paisa de, wahi jeetta hai? Galat."),
("29 Dec","Mangal","Carousel","Ads ki bhasha: 6 shabd","Ad ka result samajhna hai? Ye 6 shabd jaano"),
("30 Dec","Budh","Reel","Reach vs Impressions","Reel par 5,000 views aaye, followers nahi badhe?"),
("31 Dec","Guru","Carousel","2026 ke 5 digital marketing sabak","2026 mein digital marketing ke 5 sabak"),
("1 Jan","Shukra","Reel","Naye saal ke 3 skill goals","Naya saal, nayi skill. Ye 3 goals banao"),
("2 Jan","Shani","Poll","2027 mein kya seekhna hai","2027 mein aap kya seekhna chahte ho?"),
("3 Jan","Ravi","Reel","Classroom ka ek din (asli clip)","HSIM Chandigarh ke classroom mein ek din"),
("4 Jan","Som","Reel","Google par 4 tarah ke search","Aap 'notes' search karte ho ya 'best laptop'?"),
("5 Jan","Mangal","Carousel","ChatGPT prompt formula","ChatGPT se bekaar jawab? Prompt mein 4 cheezein daalo"),
("6 Jan","Budh","Reel","Myth: SEO ek baar ka kaam","SEO ek baar karo, kaam khatam? Sabse bada jhooth"),
("7 Jan","Guru","Reel","Google Business Profile ki 5 cheezein","Dukaan ki Google profile poori bharo, 5 cheezein"),
("8 Jan","Shukra","Reel","Student ki kahani (permission se)","[Student ki sabse badi pareshani]"),
("9 Jan","Shani","Quiz","Digital marketing quiz, 5 sawal","5 sawal. Kitne sahi aaye?"),
("10 Jan","Ravi","Carousel","Quiz ke jawab + sabak","Quiz ke jawab aur is hafte ke sabak"),
("11 Jan","Som","Reel","Marketing funnel","Aap phone seedha nahi khareedte, pehle reviews dekhte ho"),
("12 Jan","Mangal","Carousel","Content pillars: page par kya post karein","Page par roz kya post karein? Ye 4 type"),
("13 Jan","Budh","Poster","Lohri ki shubhkamnayein","HSIM Chandigarh ki taraf se Lohri ki shubhkamnayein"),
("14 Jan","Guru","Reel","Tyohaar par local business ka marketing, 3 tips","Tyohaar aa raha hai? Marketing aise karo"),
("15 Jan","Shukra","Reel","Trainer se 3 sawal","Digital marketing kahan se shuru karein? Trainer ka jawab"),
]
weeks = [
 ("Hafta 1", "17 se 20 Dec", "Shuruaat: local pehchaan aur HSIM ka introduction", 0, 4),
 ("Hafta 2", "21 se 27 Dec", "SEO, free tools aur jhooth", 4, 11),
 ("Hafta 3", "28 Dec se 3 Jan", "Ads, reach aur naya saal", 11, 18),
 ("Hafta 4", "4 se 10 Jan", "Search, ChatGPT aur local business", 18, 25),
 ("Hafta 5", "11 se 15 Jan", "Funnel, content plan aur tyohaar", 25, 30),
]
tag = {"Reel":"r","Carousel":"c","Poll":"p","Quiz":"p","Poster":"o"}
def summary(rs):
    from collections import Counter
    c = Counter("Poll/Quiz" if f in ("Poll","Quiz") else ("Poster" if f=="Poster" else f) for _,_,f,_,_ in rs)
    return ", ".join(f"{v} {k}" for k, v in c.items())
sections = []
for i, (nm, rng, theme, a, b) in enumerate(weeks):
    rs = rows[a:b]
    trs = "\n".join(f"<tr><td><b>{d}</b><br><span class='day'>{day}</span></td><td><span class='t {tag[f]}'>{f}</span></td><td><b>{html.escape(topic)}</b><br><span class='hook'>{html.escape(hook)}</span></td><td class='ck'>[ ] Posted</td></tr>" for d,day,f,topic,hook in rs)
    sections.append(f"""<section class="{'first' if i==0 else 'pb'}"><h2>{nm}: {rng}</h2>
<div class="theme"><b>Is hafte ka mudda:</b> {theme}. <b>Kul:</b> {summary(rs)}.</div>
<table><tr><th>Date</th><th>Format</th><th>Kya post karein / pehli line (hook)</th><th>Status</th></tr>{trs}</table></section>""")
page = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@page{{size:A4;margin:12mm}}
body{{font-family:Arial,Helvetica,sans-serif;font-size:12px;color:#1b1b1b}}
h1{{color:#0a46af;font-size:21px;margin:0}} .sub{{color:#555;margin:3px 0 10px}}
h2{{color:#d71e5a;font-size:17px;margin:14px 0 4px}}
.box{{background:#eef3fb;border:1px solid #c9d3e6;padding:8px 11px;margin:6px 0 10px;line-height:1.6}}
.theme{{margin:2px 0 8px;color:#333}}
table{{border-collapse:collapse;width:100%}} th{{background:#0a46af;color:#fff;text-align:left;padding:6px;font-size:11.5px}}
td{{border:1px solid #c9d3e6;padding:7px 6px;vertical-align:top}} tr:nth-child(even) td{{background:#f6f8fd}}
tr{{break-inside:avoid}} .day{{color:#666;font-size:10.5px}} .hook{{color:#444}} .ck{{white-space:nowrap;color:#777;width:70px}}
.t{{display:inline-block;padding:2px 8px;border-radius:9px;color:#fff;font-weight:bold;font-size:10.5px}}
.r{{background:#d71e5a}}.c{{background:#0a46af}}.p{{background:#2e8b57}}.o{{background:#e08a00}}
.pb{{break-before:page}} .note{{margin-top:12px;color:#444;line-height:1.5}}
</style></head><body>
<h1>HSIM Chandigarh: 30 din ka posting calendar</h1>
<div class="sub">Instagram + Facebook | 17 Dec 2026 se 15 Jan 2027 | Hafte ke hisaab se</div>
<div class="box"><b>Posting ka tareeka:</b><br>
- Roz 1 post (Instagram par, wahi Facebook par bhi) aur roz 2-3 Stories.<br>
- Haftay mein 4 Reels, 2 Carousels, 1 Poll/Quiz.<br>
- Time: shaam 7 se 9 baje (2 hafte baad Insights dekh kar badlein).<br>
- Har post par: pehli line mein hook, aakhir mein ek sawal, 5-8 hashtags (#chandigarh #tricity #digitalmarketing #hsim), Chandigarh ka location tag.<br>
- Pehle 1 ghante mein har comment ka jawab dein.</div>
{''.join(sections)}
<div class="note"><b>Dhyan rakhein:</b> [ ] wali posts (18 Dec, 8 Jan) mein trainer ya student ki asli baat bharni hai. Student ki permission zaroor lein. Followers ya reach ki guarantee nahi di ja sakti.</div>
</body></html>"""
open("weekly_calendar.html","w").write(page)
