import datetime as dt
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter

D = lambda m, d, y=2026: dt.date(y, m, d)
DAYS = ["Somvar", "Mangalvar", "Budhvar", "Guruvar", "Shukravar", "Shanivar", "Ravivar"]
SERIES = {0: "Seekho Somvar", 1: "Tool Tuesday", 2: "Myth vs Fact", 3: "Chandigarh Local", 4: "Trainer / Student Spotlight", 5: "Poll aur Quiz", 6: "Weekly Recap"}
IG_TAGS = "#chandigarh #tricity #chandigarhstudents #digitalmarketing #seo #learndigitalmarketing #hsim"
LOCAL_TAGS = " #chandigarhbusiness #smallbusiness"
FB_TAGS = "#Chandigarh #DigitalMarketing #HSIM"
HANDLE = "@hsim.chandigarh"

T = []
def add(d, fmt, pillar, topic, hook, pts, q, src, story, kind="info"):
    T.append(dict(d=d, fmt=fmt, pillar=pillar, topic=topic, hook=hook, pts=pts, q=q, src=src, story=story, kind=kind))

add(D(12,17),"Reel (28 sec)","Local","Google Maps par upar kaise aayein","Chandigarh mein 'cafe near me' search karte ho to pehla wala upar kaise aata hai?",
 ["Relevance: aapki category aur description search se kitni milti hai","Distance: search karne wale se aap kitne paas ho","Prominence: reviews, website aur mentions se aap kitne jaane-maane ho"],
 "Aapke sector ki kaunsi dukaan Maps par upar dikhti hai?","Google Business Profile Help","Poll: Maps par pehle kya dekhte ho, rating ya distance?")
add(D(12,18),"Reel (28 sec)","Trust","Trainer ki 30 sec ki tip (session ka clip)","[Trainer ki ek tip, ek line mein, jaise SEO ya ads se]",
 ["Trainer ek tip bolein (apne anubhav se)","Ek asli example dikhayein","Aakhir mein: save karo aur follow karo"],
 "Aapko digital marketing ka kaunsa hissa mushkil lagta hai?","Trainer ka apna anubhav","Story: class ya session ki 2 photo + 'kal ka reel dekhna'",kind="trust")
add(D(12,19),"Poll + Quiz (Story + FB post)","Engagement","Digital marketing mein sabse pehle kya seekhna chahiye?","Digital marketing mein sabse pehle kya seekhna chahiye?",
 ["Option 1: SEO","Option 2: Google Ads","Option 3: Social media","Option 4: AI tools"],
 "Vote karein aur reason comment mein likhein.","","Is poll ka natija agle hafte ka topic banayein")
add(D(12,20),"Carousel (6 slides)","Intro","HSIM Chandigarh kaun hain? (Karnal ki nayi branch)","HSIM Chandigarh: kaun hain hum aur kya karte hain?",
 ["Slide 1: hook + HSIM logo","Slide 2: HSIM Karnal ki nayi branch, ab Chandigarh mein","Slide 3: hum kaise sikhate hain (practical, live accounts par)","Slide 4: trainers ke naam aur photo","Slide 5: address aur timing","Slide 6: aur tips ke liye follow karo (8+ saal ka anubhav tabhi likhein jab ye HSIM ka sach ho)"],
 "Aap Chandigarh ke kaunse sector se ho?","","Story: branch ka chhota tour ya board ki photo",kind="intro")
add(D(12,21),"Reel (28 sec)","Education","SEO ke 3 hisse","Aapka blog ya website Google par kyun nahi dikhta? Pehle SEO ke 3 hisse samjho.",
 ["On-page: website ke andar ka kaam, jaise title, heading aur content","Off-page: doosri websites se aapki website par link (backlink)","Technical: website tez chale, mobile par theek dikhe aur Google use padh sake"],
 "Aapne kabhi blog ya website banayi hai?","Google Search Central (SEO Starter Guide)","Story: quiz, SEO ka full form kya hai?")
add(D(12,22),"Carousel (7 slides)","Education","Digital marketing ke liye 5 free tools","Digital marketing seekhne ke liye 5 free tools.",
 ["Canva: design aur poster","Google Trends: kaunsa topic chal raha hai","Google Search Console: website ka data","Google Keyword Planner: keyword ideas (Google Ads account chahiye)","Google Analytics: website par visitors"],
 "Aap kaunsa tool use karte ho?","Tools ke official help pages","Story: 'Aapne inme se kaunsa try kiya?' (emoji slider)")
add(D(12,23),"Reel (28 sec)","Education","Digital marketing ke 3 jhooth","Digital marketing matlab sirf Instagram chalana? Ye 3 jhooth hain.",
 ["Jhooth 1: sirf reels banana hota hai. Sach: Google, ads aur data bhi hota hai.","Jhooth 2: ek baar seekho, kaam khatam. Sach: platform badalte rehte hain.","Jhooth 3: sirf creative log kar sakte hain. Sach: planning aur analytics wale bhi chahiye."],
 "Aur kaunsa jhooth suna hai?","Aam marketing ki jaankari","Story: myth ya fact sticker")
add(D(12,24),"Carousel (6 slides)","Local","Local business ke liye Instagram bio checklist","Chandigarh ka dukaandaar ho? Instagram bio mein ye 4 cheezein zaroor rakho.",
 ["Name mein wo keyword jisse log aapko dhoondhein","Bio mein 1 line: aap kya karte ho aur kahan","Ek hi link: WhatsApp ya website","Highlights mein apna sabse achha kaam"],
 "Aapka bio kya hai?","Instagram Help Center","Story: 'Apna bio bhejo, hum 1 tip denge'")
add(D(12,25),"Greeting (1 image)","Greeting","Merry Christmas","HSIM Chandigarh ki taraf se Christmas ki shubhkamnayein.",
 ["1 image, HSIM logo, chhoti wish. Zabardasti promotion nahi."],"","","Story: wish card",kind="greeting")
add(D(12,26),"Quiz (Story + FB post)","Engagement","Myth ya Fact?","Myth ya Fact? Click ke baad ka page bhi ad ki quality ka hissa hota hai.",
 ["Jawab agle din post karein: Fact, Google ad quality mein landing page experience bhi gina jaata hai"],
 "Aapka jawab comment mein likhein.","","Story: jawab ka reveal kal")
add(D(12,27),"Carousel (6 slides)","Education","Is hafte ke 3 sabak (recap)","Is hafte ke 3 sabak: SEO, free tools aur 3 jhooth.",
 ["Slide 1: hook","Slide 2: SEO ke 3 hisse (1 line)","Slide 3: 5 free tools (naam)","Slide 4: 3 jhooth (1 line)","Slide 5: kaunsa sabse kaam ka laga? Comment karo"],
 "Aapko is hafte ka kaunsa sabak sabse kaam ka laga?","Is hafte ki posts","Story: week ki best post dobara share karein")
add(D(12,28),"Reel (28 sec)","Education","Google Ads kaise kaam karta hai","Google Ads mein jo sabse zyada paisa de, wahi jeetta hai? Galat.",
 ["Aap tab paise dete ho jab koi ad par click kare (pay per click)","Ad kahan dikhega ye bid aur quality dono se tay hota hai","Quality: ad kitna relevant hai aur click ke baad ka page kaisa hai"],
 "Kya aapne kabhi kisi ad par click kiya hai?","Google Ads Help (Ad Rank)","Story: poll, ad par click karte ho ya skip?")
add(D(12,29),"Carousel (7 slides)","Education","Ads ki bhasha: 6 shabd","Ad ka result samajhna hai? Ye 6 shabd jaano.",
 ["Impressions: ad kitni baar dikha","Reach: kitne alag logon ko dikha","CTR = clicks / impressions","CPC = kharcha / clicks","CPA = kharcha / results","ROAS: ad par lagaye paise se kitni bikri"],
 "Kaunsa shabd naya laga?","Aam advertising ka hisaab","Story: 'CTR ka full form?' quiz")
add(D(12,30),"Reel (28 sec)","Education","Reach, Impressions, Engagement","Reel par 5,000 views aaye par followers nahi badhe? Reach aur impressions ka fark samjho.",
 ["Reach: kitne alag logon ne dekha","Impressions: kitni baar dikha (ek insaan ne 3 baar dekha to 3)","Engagement: like, comment, share aur save"],
 "Aapki sabse zyada views wali reel par kitne views gaye?","Instagram ya Meta Business Help","Story: apni reel ka reach bhejo, hum bataenge")
add(D(12,31),"Carousel (6 slides)","Education","2026 ke 5 digital marketing sabak (hamari list)","2026 mein digital marketing ke 5 sabak.",
 ["AI tools ka sahi use zaroori ho gaya","Short video ka zor badha","Search ke tareeke badal rahe hain","Local search (Maps) ki ahmiyat","Content ki quality ginti se zyada zaroori","(Ye hamari raay hai, aap apni bhi jod sakte hain)"],
 "Aapka is saal ka sabse bada sabak kya raha?","Hamari raay","Story: 2026 ki best post ka recap",)
add(D(1,1,2027),"Reel (30 sec)","Trust","Naye saal ke 3 skill goals","Naya saal, nayi skill. Ye 3 goals banao.",
 ["Ek skill chuno: SEO, ads, social media ya AI","Roz 30 minute do, kam se kam ek mahine","Mahine mein ek chhota project banao aur portfolio mein daalo"],
 "Aapka pehla goal kya hai?","","Story: 'Naye saal ka ek goal likho' sticker")
add(D(1,2,2027),"Poll + Quiz (Story + FB post)","Engagement","2027 mein aap kya seekhna chahte ho?","2027 mein aap kya seekhna chahte ho?",
 ["Option 1: SEO","Option 2: Google Ads","Option 3: Social media","Option 4: AI tools"],
 "Reason comment mein likhein.","","Natija agle mahine ke topic mein use karein")
add(D(1,3,2027),"Reel (30 sec)","Trust","Classroom ka ek din (asli clip)","HSIM Chandigarh ke classroom mein ek din kaisa hota hai?",
 ["Asli clip: live account par kaam, trainer ka session","Text: practical kaam kaise hota hai"],
 "Aap kaunsa topic classroom mein dekhna chahte ho?","","Story: class ki photo",kind="trust")
add(D(1,4,2027),"Reel (28 sec)","Education","Google par 4 tarah ke search","Aap Google par 'notes' search karte ho ya 'best laptop'? Ye dono alag tarah ke search hain.",
 ["Jaanne ke liye: 'SEO kya hai'","Brand dhoondhne ke liye: 'Nike shoes'","Compare karne ke liye: 'best laptop under 50000'","Khareedne ke liye: 'laptop price near me'"],
 "Aap sabse zyada kaunsa search karte ho?","Aam SEO ki jaankari","Story: kaunsa search type? emoji slider")
add(D(1,5,2027),"Carousel (6 slides)","Education","ChatGPT se achha jawab lene ka formula","ChatGPT se caption ya idea mangte ho aur jawab bekaar aata hai?",
 ["Prompt mein 4 cheezein: Role, Task, Context, Format","Example: 'Tum ek digital marketer ho. College fest ke liye 3 Instagram captions likho. Audience college students. Hindi mein, chhote.'","Jawab ko ek baar khud padh kar theek zaroor karo"],
 "Aap ChatGPT se sabse zyada kya poochte ho?","Aam prompt-writing ka tareeka","Story: apna prompt bhejo")
add(D(1,6,2027),"Reel (28 sec)","Education","Myth: SEO ek baar karo, kaam khatam","SEO ek baar karo aur kaam khatam? Ye sabse bada jhooth hai.",
 ["Myth: SEO ek baar ka kaam hai","Sach: Google ke niyam aur competition badalte rehte hain","Isliye SEO lagataar karna padta hai"],
 "Aapne SEO ke baare mein aur kya suna hai?","Google Search Central","Story: myth ya fact sticker")
add(D(1,7,2027),"Reel (28 sec)","Local","Google Business Profile poori kaise bharein","Chandigarh mein apni dukaan ki Google profile poori bharo, 5 cheezein.",
 ["Sahi category chuno","Address aur timing sahi likho","Photos daalo","Reviews ka jawab do","Phone ya website ka link dalo"],
 "Aapki dukaan ya business ki profile Google par hai?","Google Business Profile Help","Story: apni dukaan ka Maps screenshot bhejo")
add(D(1,8,2027),"Reel (30 sec)","Trust","Student ki kahani (hook pehle, naam baad mein)","[Student ka hook: unki sabse badi pareshani ya sawal]",
 ["Student 3 line mein apni kahani bolein: pehle kya soch, kya seekha, ab kya kar rahe hain","Sirf asli baat, koi result jo sach nahi wo nahi","Permission zaroor lein"],
 "Aap bhi isi soch mein ho? Comment karo.","Student ki apni kahani","Story: student ki photo (permission se)",kind="trust")
add(D(1,9,2027),"Quiz (Story + FB post)","Engagement","Digital marketing quiz (5 sawal)","5 sawal. Kitne sahi aaye?",
 ["1. SEO ka full form?","2. CPC ka matlab?","3. Reach aur impressions mein fark?","4. Local SEO ke 3 factor?","5. Search intent ke 4 type?"],
 "Apna score comment mein likhein.","","Jawab kal recap mein dein")
add(D(1,10,2027),"Carousel (6 slides)","Education","Quiz ke jawab + is hafte ke sabak","Quiz ke jawab aur is hafte ke 3 sabak.",
 ["Slide 1: hook","Slide 2: quiz ke 5 jawab","Slide 3: ChatGPT ka formula (1 line)","Slide 4: SEO ek baar ka kaam nahi (1 line)","Slide 5: Business profile ki 5 cheezein"],
 "Aapka score kya raha?","Is hafte ki posts","Story: top scorer ko shout-out")
add(D(1,11,2027),"Reel (28 sec)","Education","Marketing funnel","Aap phone ya shoes seedha nahi khareedte, pehle reviews dekhte ho. Marketing isi par chalti hai.",
 ["Awareness: pata chalta hai, reel ya video se","Consideration: reviews dekhta hai aur 2-3 options compare karta hai","Conversion: offer dekhkar faisla leta hai"],
 "Aap kuch khareedne se pehle kya dekhte ho?","Aam marketing ka framework","Story: poll, reviews ya price pehle?")
add(D(1,12,2027),"Carousel (6 slides)","Education","Content pillars: page par kya post karein","Page par roz kya post karein? Ye 4 type ke post baari baari daalo.",
 ["Seekhne wali post, jaise tips","Kaam dikhane wali post, jaise project ya example","Logon se baat karne wali post, jaise poll ya sawal","News ya update"],
 "Aapka page kaunsa type zyada daalta hai?","Aam content marketing ka framework","Story: apna content plan bhejo")
add(D(1,13,2027),"Greeting (1 image)","Greeting","Lohri ki shubhkamnayein","HSIM Chandigarh ki taraf se aap sabko Lohri ki hardik shubhkamnayein.",
 ["1 image, HSIM logo, Lohri wish. Zabardasti promotion nahi."],"","","Story: wish card + Lohri ki photo",kind="greeting")
add(D(1,14,2027),"Reel (28 sec)","Local","Tyohaar par local business ka marketing: 3 tips","Tyohaar aa raha hai? Apne business ka marketing aise karo.",
 ["Offer ya wish ka post pehle se plan karo","Festival ke hisaab se alag poster aur reel banao","Google profile par naye timing ya offer daalo"],
 "Aapka business tyohaar par kya karta hai?","Aam marketing ki jaankari","Story: offer ka example poster")
add(D(1,15,2027),"Reel (30 sec)","Trust","Trainer se 3 sawal","Digital marketing seekhna kahan se shuru karein? Trainer ka jawab.",
 ["Sawal 1: [sawal], jawab: [trainer ka jawab]","Sawal 2: [sawal], jawab: [trainer ka jawab]","Sawal 3: [sawal], jawab: [trainer ka jawab]"],
 "Aap trainer se kya poochna chahte ho?","Trainer ka apna anubhav","Story: sawal sticker, 'trainer se poochho'",kind="trust")

# ---- build captions
def caption(t):
    pts = t["pts"]
    b = "\n".join(f"- {p}" for p in pts)
    k = t["kind"]
    if k == "greeting": return t["hook"]
    if t["pillar"] == "Engagement":
        body = [p for p in pts if not p.lower().startswith(("jawab",))]
        c = t["hook"] + ("\n\n" + "\n".join(p if p[:2].rstrip(".").isdigit() else "- " + p for p in body) if body else "")
        return c + ("\n\n" + t["q"] if t["q"] else "")
    if k == "trust":
        return t["hook"] + "\n\n" + t["q"] + f"\n\nAur digital marketing tips ke liye follow karo {HANDLE}"
    if k == "intro":
        return "HSIM Chandigarh, HSIM Karnal ki nayi branch.\nYahan hum digital marketing ki jaankari seedhi aur practical tareeke se baantenge.\n\n" + t["q"] + f"\nAur tips ke liye follow karo {HANDLE}"
    c = t["hook"] + "\n\n" + b + "\n\n" + t["q"]
    if t["src"]: c += f"\nSource: {t['src']}"
    c += f"\nSave karo aur dost ko bhejo. Aur tips ke liye follow karo {HANDLE}"
    return c

FONT = "Arial"; thin = Side(style="thin", color="BBBBBB"); border = Border(left=thin, right=thin, top=thin, bottom=thin)
hdr = PatternFill("solid", fgColor="0A46AF"); yel = PatternFill("solid", fgColor="FFFF00"); alt = PatternFill("solid", fgColor="EEF3FB")
pf = {"Education": "D9F2D9", "Local": "CFE0FA", "Trust": "FFE6B3", "Intro": "FBD5E2", "Engagement": "E6E6E6", "Greeting": "FFF2CC"}
def head(ws, r, vals, widths):
    for j, v in enumerate(vals, 1):
        c = ws.cell(r, j, v); c.font = Font(name=FONT, bold=True, color="FFFFFF"); c.fill = hdr; c.border = border
        c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center"); ws.column_dimensions[get_column_letter(j)].width = widths[j-1]
def title(ws, t, sub=None):
    ws["A1"] = t; ws["A1"].font = Font(name=FONT, size=15, bold=True, color="0A46AF")
    if sub: ws["A2"] = sub; ws["A2"].font = Font(name=FONT, size=10, color="555555")
def rows(ws, r0, data, widths_h=None, wrapcols=None):
    for i, row in enumerate(data):
        for j, v in enumerate(row, 1):
            c = ws.cell(r0 + i, j, v); c.font = Font(name=FONT, bold=(j == 1)); c.border = border; c.alignment = Alignment(wrap_text=True, vertical="top")
        if widths_h: ws.row_dimensions[r0 + i].height = widths_h

wb = Workbook()
# ---- 1 Profile analysis
pa = wb.active; pa.title = "Profile Analysis"
title(pa, "@hsim.chandigarh: profile ka analysis (16 Dec 2026 ka screenshot)", "Sirf ek screenshot (profile aur Reels tab ke pehle 4 items) dekha gaya hai. Followers, reach, insights aur baaki posts nahi dikhe, to unka analysis isme nahi hai.")
head(pa, 4, ["Cheez", "Abhi (screenshot se)", "Observation", "Kya badlein"], [24, 48, 52, 58])
A = [
 ("Naam / handle", "hsim.chandigarh. Naam: 'HSIM - Hindustan school of Internet Marketing'", "Naam mein shehar aur keyword nahi. Instagram ka Name field search mein aata hai.", "Name: 'HSIM Chandigarh | Digital Marketing'. Isse 'digital marketing chandigarh' search mein aane ka mauka badhta hai."),
 ("Numbers", "37 posts, 379 followers, 7 following", "Starting phase. 37 posts hain, matlab content shuru ho chuka hai.", "Followers badhane ke liye regular series aur local reach par kaam karein (calendar mein hai)."),
 ("Bio", "'8+ years Experienced Digital Marketing Institute. Ai + Practical Skills + 100% Placement Support. Phone 9053070530.'", "Bio mein Chandigarh ya 'HSIM Karnal ki branch' nahi hai. '100% Placement Support' ek pakka daava hai.", "Shehar aur branch ka zikr jodein. '8+ saal' tabhi likhein jab wo HSIM ka sach ho (HSIM Karnal ke hisaab se). '100%' ki jagah 'Placement assistance' jaisa wording lein, jab tak proof na ho."),
 ("Link", "instagram.com/hsim.official aur '1 more'", "Link doosre Instagram page ka hai, jisse naya visitor kuch aur nahi kar paata.", "Ek kaam ka link rakhein: WhatsApp ya Linktree ya website. Dono Instagram page ke link ki jagah."),
 ("Visual brand", "HSIM ka neela aur pink design, logo har poster par", "Consistent aur pehchaan wala. Ye achhi baat hai.", "Wahi rakhein. Posters par text kam aur bada rakhein."),
 ("Content type (Reels tab)", "1) SEO Topic Coverage Session (trainer, PR). 2) Success Story, Inderjeet. 3) Ek reel (19 likes, 2 comments). 4) 'Digital Marketing is Not Just One Thing, It's a Mix of 4 Things'.", "Education, trainer aur student ka mix hai. Ye sahi disha hai. 4 hisse wala reel seedha education hai.", "Education wale reels badhayein (weekly series). Trainer session ke chhote clips banayein."),
 ("Engagement (ek reel)", "19 likes, 2 comments (379 followers par)", "Chhote page ke hisaab se theek, par comments kam hain.", "Har post ke end mein ek sawal poochhein aur pehle 1 ghante mein comments ka jawab dein."),
 ("Shehar / local pehchaan", "Naam mein hai, par posts aur bio mein kam", "Chandigarh ka local angle abhi kam dikh raha hai.", "Hafta mein 1 'Chandigarh Local' post, #chandigarh #tricity hashtags, aur location tag lagayein."),
 ("Branch ki pehchaan", "Bio mein nahi dikha", "Log nahi jaante ki ye Karnal wale HSIM ki hi branch hai.", "Bio aur ek intro post mein likhein: 'HSIM Karnal ki nayi branch'."),
 ("Kya nahi dikha", "Highlights, grid ke baaki posts, insights, Facebook page", "—", "In sab ke screenshot bhejenge to analysis aur sahi hoga."),
]
rows(pa, 5, A, 78)

# ---- 2 Strategy
st = wb.create_sheet("Strategy")
title(st, "30 din ki strategy (starting phase)", "Report ke conclusion (competitors aur HSIM YouTube ka analysis) aur profile ke analysis se bani.")
head(st, 4, ["Cheez", "Kya karein"], [28, 130])
S = [
 ("Report se seekh", "Regular rehna hi fark banata hai (45 mein se 23 channel hi active the). Poster aur carousel sabse zyada, phir polls. Hooks jo chale: time-box wala seekhne ka vaada, khabar + solution, career/degree ka pain, relatable comedy. Student ka naam pehle wala testimonial kamzor raha."),
 ("Is page ki zaroorat", "Naya page hai, 379 followers. Isliye pehle 30 din mein: (1) log pehchanein ki ye kaun hain, (2) kaam ki jaankari se bharosa banta hai, (3) Chandigarh ke log page ko dhoondh paayein."),
 ("Mix (80/20)", "80% jaankari aur bharosa (Education 45%, Local 15%, Trust 20%), 20% baatcheet aur wish (Engagement, Greeting, Intro). Course ka pitch is calendar mein nahi hai. Agar chahein to 'Optional (soft)' tab se haftay mein 1 post badal sakte hain."),
 ("Haftay ki series", "Somvar: Seekho Somvar (reel). Mangalvar: Tool Tuesday (carousel). Budhvar: Myth vs Fact (reel). Guruvar: Chandigarh Local (reel ya carousel). Shukravar: Trainer / Student Spotlight (reel). Shanivar: Poll aur Quiz. Ravivar: Weekly Recap."),
 ("Kitna post", "Instagram par roz 1 main post (haftay mein 4 reels, 2 carousels, 1 poll/quiz) aur roz 2-3 Stories. Facebook par wahi post (Reels bhi). Weekdays par shaam 7-9 baje, 2 hafte baad Insights se badlein."),
 ("Facebook", "Maine Facebook page abhi dekha nahi. Instagram ki post wahi Facebook par bhi daalein. Facebook par caption thoda lamba aur local logon ke liye (Chandigarh, Mohali, Panchkula). Page ka naam 'HSIM Chandigarh' rakhein aur About mein 'HSIM Karnal ki branch' likhein."),
 ("Local reach (Chandigarh)", "Har post mein location tag. Hashtags: #chandigarh #tricity #chandigarhstudents. Local colleges aur student groups ko tag ya collab post. Chandigarh ke local dukaandaaron ke liye 'Chandigarh Local' series."),
 ("Trust badhane ke liye", "Trainer ka chehra baar baar. Session ke 30 sec ke clips. Student ki kahani hook pehle (naam baad mein), permission ke saath. Educational post mein source likhein (Google, Meta ka help page)."),
 ("Engagement ka tareeka", "Har post ke end mein ek sawal. Pehle 1 ghante mein comments ka jawab. Story par roz poll ya question sticker. Jo reel zyada save ya share ho, uska part 2 banayein."),
 ("Kya track karein", "Weekly Tracker mein har Ravivar followers, reach aur posts. Jo post zyada save, share ya follower laaye, usi tarah ki aur banayein."),
 ("Dhyan rakhein", "Followers ya reach ki guarantee nahi di ja sakti. Job, placement, fees ya '100%' wale daave tabhi likhein jab proof ho. Student ki photo aur kahani ki permission lein. [Bracket] mein asli detail bharein."),
]
rows(st, 5, S, 66)

# ---- 3 Calendar
cal = wb.create_sheet("30 Din Calendar")
title(cal, "30 din ka calendar: 17 Dec 2026 se 15 Jan 2027", "Instagram + Facebook. Peele columns aap bharein. Example: Status = Posted, Link = https://instagram.com/p/abc, Reach/Likes = 450 reach, 38 likes.")
CH = ["Date", "Din", "Series", "Format", "Pillar", "Topic", "Hook (pehli line)", "Slides / main points", "Caption (copy karke daalein)", "Source (caption mein)", "Story ka idea", "Hashtags (Instagram)", "Hashtags (Facebook)", "Status", "Link (aap bharein)", "Reach / Likes (aap bharein)"]
CW = [12, 11, 20, 18, 12, 30, 44, 56, 70, 26, 34, 40, 24, 12, 26, 20]
head(cal, 4, CH, CW); cal.row_dimensions[4].height = 34
for i, t in enumerate(T):
    r = 5 + i; d = t["d"]
    assert d == D(12,17) + dt.timedelta(days=i), (d, i)
    tags = IG_TAGS + (LOCAL_TAGS if t["pillar"] == "Local" else "")
    OVR = {D(12,20): "HSIM ka introduction (ek baar)", D(12,25): "Shubhkamna", D(12,31): "Saal ka recap", D(1,1,2027): "Naya saal", D(1,3,2027): "Classroom ka din", D(1,13,2027): "Shubhkamna"}
    vals = [d, DAYS[d.weekday()], OVR.get(d, SERIES[d.weekday()]), t["fmt"], t["pillar"], t["topic"], t["hook"], "\n".join(f"{j+1}. {p}" for j, p in enumerate(t["pts"])), caption(t), t["src"], t["story"], tags, FB_TAGS, "Baaki", None, None]
    for j, v in enumerate(vals, 1):
        c = cal.cell(r, j, v); c.font = Font(name=FONT, bold=(j == 3)); c.border = border; c.alignment = Alignment(wrap_text=True, vertical="top")
    cal.cell(r, 1).number_format = "dd mmm yyyy"; cal.cell(r, 5).fill = PatternFill("solid", fgColor=pf[t["pillar"]])
    for j in (14, 15, 16): cal.cell(r, j).fill = yel
    cal.row_dimensions[r].height = 140
LAST = 4 + len(T)
dv = DataValidation(type="list", formula1='"Baaki,Ban raha hai,Posted"', allow_blank=False); cal.add_data_validation(dv); dv.add(f"N5:N{LAST+20}")
cal.freeze_panes = "D5"; cal.auto_filter.ref = f"A4:P{LAST}"

# ---- 4 Optional soft posts
op = wb.create_sheet("Optional (soft)")
title(op, "Optional: halke pitch wali posts", "Ye calendar ka hissa nahi hain. Chahein to haftay mein ek post ko inse badal sakte hain. Sirf wahi likhein jo sach ho.")
head(op, 4, ["Post", "Format", "Kya likhein", "Dhyan rakhein"], [34, 18, 70, 60])
OP = [
 ("Branch ka tour", "Reel (20-30 sec)", "HSIM Chandigarh ke classroom aur lab ka asli tour. Address aur timing aakhri frame par.", "Sirf asli jagah dikhayein."),
 ("Student result ya certificate", "Poster", "Student ka asli kaam ya certificate (permission ke saath).", "Koi result tabhi likhein jab sach ho."),
 ("Demo class ka invite", "Poster + Story", "Demo class ki date, time aur jagah. Sirf jab asli batch ya session ho.", "Fees ya offer tabhi likhein jab tay ho."),
 ("Admission ka process (FAQ)", "Carousel", "Course kaise join karein, kya documents chahiye, kitna time lagta hai.", "Asli process likhein, andaza nahi."),
 ("Placement assistance kaise kaam karti hai", "Carousel", "Kya madad milti hai (resume, interview practice, openings ki jaankari).", "'100% placement' ka daava tabhi jab proof ho. Warna 'assistance' likhein."),
]
rows(op, 5, OP, 50)

# ---- 5 Stories
sp = wb.create_sheet("Stories Plan")
title(sp, "Roz ki Stories (2-3 per din)", "Stories se followers se rishta banta hai aur reach badhti hai. Har din ye 3 mein se 2-3 daalein.")
head(sp, 4, ["Din", "Story 1", "Story 2", "Story 3"], [14, 44, 44, 44])
SP = [
 ("Somvar", "Aaj ka reel (share karein)", "Question sticker: 'Aaj ka sawal'", "Class ya office ki 1 photo"),
 ("Mangalvar", "Aaj ka carousel (share karein)", "Poll: 'Kaunsa tool try kiya?'", "Trainer ki 1 tip (text)"),
 ("Budhvar", "Myth ya Fact (sticker)", "Aaj ka reel (share karein)", "Behind the scenes photo"),
 ("Guruvar", "Chandigarh local tip", "Poll: local sawal", "Student ya trainer ki photo (permission se)"),
 ("Shukravar", "Spotlight ka clip ya photo", "Question: 'Trainer se poochho'", "Weekend ke liye ek challenge"),
 ("Shanivar", "Poll ya quiz", "Result ka reveal", "Aaj ka mazedaar moment"),
 ("Ravivar", "Is hafte ka recap", "Agle hafte ka teaser", "'Aap kya dekhna chahte ho?' poll"),
]
rows(sp, 5, SP, 34)

# ---- 6 Weekly tracker
wt = wb.create_sheet("Weekly Tracker")
title(wt, "Haftay ka tracker", "Neele cells input hain. 'Posts done' calendar ke Status se apne aap ginta hai. Har Ravivar followers aur reach likhein. Starting followers screenshot se (16 Dec 2026).")
head(wt, 4, ["Hafta", "Shuru", "Khatam", "Posts planned", "Posts done", "Instagram followers", "IG gain", "Facebook followers", "FB gain", "IG reach (7 din)", "Best post"], [26, 13, 13, 14, 12, 18, 11, 18, 11, 16, 28])
weeks = [("Start (16 Dec)", D(12,16), D(12,16)), ("Hafta 1 (17-20 Dec)", D(12,17), D(12,20)), ("Hafta 2 (21-27 Dec)", D(12,21), D(12,27)), ("Hafta 3 (28 Dec-3 Jan)", D(12,28), D(1,3,2027)), ("Hafta 4 (4-10 Jan)", D(1,4,2027), D(1,10,2027)), ("Hafta 5 (11-15 Jan)", D(1,11,2027), D(1,15,2027))]
CAL = "'30 Din Calendar'"
for i, (nm, a, b) in enumerate(weeks):
    rr = 5 + i
    plan = "-" if i == 0 else f'=COUNTIFS({CAL}!$A$5:$A${LAST+20},">="&$B{rr},{CAL}!$A$5:$A${LAST+20},"<="&$C{rr})'
    done = "-" if i == 0 else f'=COUNTIFS({CAL}!$A$5:$A${LAST+20},">="&$B{rr},{CAL}!$A$5:$A${LAST+20},"<="&$C{rr},{CAL}!$N$5:$N${LAST+20},"Posted")'
    ig = 379 if i == 0 else None
    gi = "-" if i == 0 else f'=IF(F{rr}="","",F{rr}-F{rr-1})'
    gf = "-" if i == 0 else f'=IF(H{rr}="","",H{rr}-H{rr-1})'
    vals = [nm, a, b, plan, done, ig, gi, None, gf, None, None]
    for j, v in enumerate(vals, 1):
        c = wt.cell(rr, j, v); c.font = Font(name=FONT, color="0000FF" if (i == 0 and j == 6) else "000000"); c.border = border; c.alignment = Alignment(horizontal="center" if j > 1 else "left")
    wt.cell(rr, 2).number_format = "dd mmm yyyy"; wt.cell(rr, 3).number_format = "dd mmm yyyy"
    for j in (6, 8, 10, 11):
        if not (i == 0 and j == 6): wt.cell(rr, j).fill = yel
tr = 5 + len(weeks)
wt.cell(tr, 1, "Kul"); wt.cell(tr, 4, f"=SUM(D6:D{tr-1})"); wt.cell(tr, 5, f"=SUM(E6:E{tr-1})")
for j in range(1, 12): c = wt.cell(tr, j); c.font = Font(name=FONT, bold=True); c.border = border
wt.cell(tr + 2, 1, "Source: Instagram profile screenshot, 16 Dec 2026 (379 followers).").font = Font(name=FONT, italic=True, size=9)

# ---- 7 Rules
ru = wb.create_sheet("Rules aur Hashtags")
title(ru, "Har post ke niyam aur hashtags")
head(ru, 3, ["Cheez", "Kya karein"], [30, 120])
R = [
 ("Pehli line (hook)", "Pehli line mein sawal ya wada. Reel mein pehle 3 second, carousel mein pehli slide. 'Hello dosto' se shuru nahi."),
 ("Reel", "25 se 30 sec, Hindi subtitle, har 3-5 sec mein cut, pehle frame par bada text, aakhir mein sawal."),
 ("Carousel", "1 slide = 1 baat, bada text, HSIM ka neela aur pink, logo kone mein. Aakhri slide par 'Save karo aur dost ko bhejo'."),
 ("Caption", "Hook, 3 point, ek sawal, source (jahan ho), aur 'follow karo'. Course ka pitch is calendar mein nahi."),
 ("Instagram hashtags", "5 se 8: #chandigarh #tricity #chandigarhstudents #digitalmarketing #seo #learndigitalmarketing #hsim. Local posts par #chandigarhbusiness #smallbusiness bhi."),
 ("Facebook hashtags", "2 se 3: #Chandigarh #DigitalMarketing #HSIM"),
 ("Location tag", "Har post par Chandigarh ka location tag lagayein."),
 ("Comments", "Pehle 1 ghante mein har comment ka jawab dein."),
 ("Collab", "Chandigarh ke colleges, student groups ya local business ke saath collab post try karein."),
 ("Permission", "Student ki photo, kahani ya kaam ki permission pehle lein."),
 ("Claims", "'100% placement', fees, salary ya result ka daava tabhi likhein jab proof ho."),
 ("Ravivar check", "Kaunsi post par sabse zyada reach, saves, shares aur followers aaye? Waise aur banayein."),
]
rows(ru, 4, R, 34)
wb.save("HSIM_Chandigarh_30_Day_Content_Calendar.xlsx"); print("saved", len(T), "days")
