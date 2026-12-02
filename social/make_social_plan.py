import datetime as dt
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter

D = lambda m, d, y=2026: dt.date(y, m, d)
DAYS = ["Somvar", "Mangalvar", "Budhvar", "Guruvar", "Shukravar", "Shanivar", "Ravivar"]
WA = "+91-90530-70530"

# (date, ig_fmt, pillar, topic, hook, points, question, cta, li)  li = None or (format, english text)
T = []
def add(d, fmt, pillar, topic, hook, pts, q, cta, li=None): T.append((d, fmt, pillar, topic, hook, pts, q, cta, li))

add(D(12,3),"Reel (28 sec)","Education","Digital marketing ke 4 hisse","Aap roz Instagram chalate ho. Iske peeche 4 cheezein kaam karti hain.",
 ["SEO: Google par search karne par aapki website ko upar laana","Paid ads: paise dekar Google ya Instagram par ad dikhana","Social media marketing: Instagram aur Facebook par page chalakar audience banana","Content marketing: kaam ke videos aur posts se logon ka bharosa jeetna"],
 "Aap abhi kaunse year mein ho?","Save + Share",
 ("Text post","You use Instagram every day. Four things work behind it:\n\n1. SEO: getting your website to appear higher on Google\n2. Paid ads: paying to show ads on Google or Instagram\n3. Social media marketing: building an audience with a page\n4. Content marketing: earning trust with useful videos and posts\n\nA business needs a mix of all four, and a student who wants a career in marketing should know all four.\n\nWhich one are you learning first?"))
add(D(12,4),"Carousel (6 slides)","Career info","Digital marketing ke 5 job roles","Digital marketing seekhne ke baad sirf ek job nahi hoti. Ye 5 roles hain.",
 ["SEO executive","Google Ads specialist","Social media manager","Content writer","Marketing analyst"],
 "Aapko inme se kaunsa role pasand hai?","Save + Comment")
add(D(12,5),"Reel (28 sec)","Education","SEO ke 3 hisse","Aapka blog ya project Google par kyun nahi dikhta? Pehle SEO ke 3 hisse samjho.",
 ["On-page: website ke andar ka kaam, jaise title, heading aur content","Off-page: doosri websites se link, jise backlink kehte hain","Technical: website tez chale, mobile par theek dikhe aur Google use padh sake"],
 "Aapne kabhi blog ya website banayi hai?","Save + Share")
add(D(12,6),"Poll (Story + FB post)","Engagement","SEO ya Google Ads: kaunsa pehle?","Digital marketing mein sabse pehle kaunsa seekhna chahiye?",
 ["Option 1: SEO","Option 2: Google Ads","Option 3: Social media","Option 4: AI tools"],
 "Vote karein aur reason comment mein likhein.","Vote + Comment",
 ("Poll","Which digital marketing skill should a student learn first?\n\nOptions: SEO / Google Ads / Social Media / AI Tools\n\nTell us why in the comments."))
add(D(12,7),"Carousel (7 slides)","Education","Google par 4 tarah ke search","Aap Google par 'notes' search karte ho ya 'best course'? Ye alag tarah ke search hain.",
 ["Jaanne ke liye: 'SEO kya hai'","Brand dhoondhne ke liye: 'HSIM Karnal'","Compare karne ke liye: 'best digital marketing course'","Khareedne ke liye: 'course fees near me'","Isse search intent kehte hain. Har search ke liye alag content chahiye."],
 "Aap sabse zyada kaunsa search karte ho?","Save + Share",
 ("Carousel (PDF)","Not every Google search means the same thing. There are 4 types:\n\n1. Informational: 'what is SEO'\n2. Navigational: a brand name\n3. Commercial: 'best digital marketing course'\n4. Transactional: 'course fees near me'\n\nThis is called search intent. Content should match it.\n\nWhich type do you search most?"))
add(D(12,8),"Reel (28 sec)","Education","Google Ads kaise kaam karta hai","Google Ads mein jo sabse zyada paisa de, wahi jeetta hai? Galat.",
 ["Aap tab paise dete ho jab koi ad par click kare (pay per click)","Ad kahan dikhega ye bid aur quality dono se tay hota hai","Quality: ad kitna relevant hai aur click ke baad ka page kaisa hai"],
 "Kya aapne kabhi kisi ad par click kiya hai?","Save + Share")
add(D(12,9),"Poster (1 image)","Education","Digital marketing ke 3 myths","Digital marketing matlab sirf Instagram chalana? Ye 3 jhooth hain.",
 ["Jhooth 1: Sirf reels banana hota hai. Sach: Google, ads aur data bhi hota hai.","Jhooth 2: Ek baar seekho, kaam khatam. Sach: platform badalte rehte hain.","Jhooth 3: Sirf creative log kar sakte hain. Sach: planning aur analytics wale bhi chahiye."],
 "Aur kaunsa jhooth suna hai?","Comment + Share",
 ("Text post","3 myths about digital marketing:\n\nMyth 1: It is only about making reels. Reality: it includes Google, ads and data.\nMyth 2: Learn once and you are done. Reality: platforms keep changing.\nMyth 3: Only creative people can do it. Reality: planning and analytics matter just as much.\n\nWhich myth have you heard?"))
add(D(12,10),"Reel (28 sec)","Education","CTR, CPC, CPA ek example se","Dost ki dukaan ke ad par Rs 1,000 lagaye. Result achha tha ya bura?",
 ["Example: ad 10,000 logon ko dikha aur 100 ne click kiya. CTR = 1%","Rs 1,000 mein 100 click: CPC = Rs 10","5 enquiry aayi: CPA = Rs 200","Ye sirf example hai, aapke numbers alag honge."],
 "Kaunsa number samajh nahi aaya?","Save")
add(D(12,11),"Carousel (6 slides)","Education","Reach, Impressions, Engagement","Reel par 5,000 views aaye par followers nahi badhe? Reach aur impressions ka fark samjho.",
 ["Reach: kitne alag logon ne dekha","Impressions: kitni baar dikha (ek insaan ne 3 baar dekha to 3)","Engagement: like, comment, share aur save","Example: reach 1,000 ho sakta hai aur impressions 1,800","Sirf likes nahi, reach aur saves dekho"],
 "Aapki sabse zyada views wali reel par kitne views gaye?","Save + Comment")
add(D(12,12),"Reel (30 sec)","Student work","HSIM students ne ye banaya","Ye 3 cheezein HSIM ke students ne classroom mein banayi.",
 ["Asli student ka kaam dikhayein (website, ad, reel ya AI video). Student ki permission zaroor lein.","Har kaam ke saath 1 line: kya seekha"],
 "Aap kaunsa project banana chahte ho?","Follow + Comment")
add(D(12,13),"Quiz (Story + FB post)","Engagement","Myth ya Fact?","Myth ya Fact? Click ke baad ka page bhi ad ki quality ka hissa hota hai.",
 ["Jawab: Fact. Google ad quality mein landing page experience bhi gina jaata hai.","Agla sawal kal ki story mein"],
 "Aapka jawab comment mein likhein.","Comment")
add(D(12,14),"Reel (28 sec)","Education","Marketing funnel","Aap phone ya course seedha nahi khareedte, pehle reviews dekhte ho. Marketing isi par chalti hai.",
 ["Awareness: pata chalta hai, reel ya video se","Consideration: reviews, comparison aur free tips dekhta hai","Conversion: demo class ya offer par faisla leta hai"],
 "Aap kuch khareedne se pehle kya dekhte ho?","Save + Share",
 ("Text post","Customers do not buy at first sight. They move through 3 stages:\n\n1. Awareness: they discover you through a reel or video\n2. Consideration: they read reviews, compare, watch free tips\n3. Conversion: they decide, for example by joining a demo class\n\nEach stage needs different content.\n\nWhat do you check before buying something?"))
add(D(12,15),"Carousel (6 slides)","AI","ChatGPT se achha jawab lene ka formula","ChatGPT se caption ya assignment ka idea mangte ho aur jawab bekaar aata hai?",
 ["Prompt mein 4 cheezein daalo: Role, Task, Context, Format","Example: 'Tum ek digital marketer ho. College fest ke liye 3 Instagram captions likho. Audience college students. Hindi mein, chhote.'","Jitna saaf prompt, utna achha jawab"],
 "Aap ChatGPT se sabse zyada kya poochte ho?","Save + Share")
add(D(12,16),"Poster (1 image)","Update","Is hafte ka digital marketing update","Is hafte Google/Instagram/Meta mein kya badla? 3 point mein.",
 ["Kya badla (official source se verify karke likhein: Google Search Central blog, Meta ya Instagram ka official announcement)","Kisko farak padega","Aap kya karein"],
 "Aapko ye update kaisa laga?","Share",None)
add(D(12,17),"Reel (28 sec)","Education","Local SEO: Google Maps par upar kaise aayein","Aap 'coaching near me' search karte ho to pehla wala upar kaise aata hai?",
 ["Relevance: aap search se kitne match karte ho (sahi category aur description)","Distance: customer se kitne paas ho","Prominence: reviews, website aur mentions se aap kitne jaane-maane ho"],
 "Aapke area ki kaunsi dukaan Maps par upar dikhti hai?","Save + Share",
 ("Text post","How does a business appear higher on Google Maps? Google lists 3 factors:\n\n1. Relevance: how well your profile matches the search\n2. Distance: how close you are to the searcher\n3. Prominence: how well-known you are (reviews, website, mentions)\n\nFill your business profile completely, add photos and ask customers for reviews.\n\nWhich local business do you see at the top in your area?"))
add(D(12,18),"Carousel (7 slides)","Course info","Digital marketing course mein kya sikhaya jata hai","Digital marketing course mein asal mein kya sikhaya jata hai?",
 ["Website aur SEO","Google Ads","Social media marketing","Content aur AI tools","Analytics (result padhna)","Practical kaam live accounts par (HSIM ka asli syllabus yahan likhein)"],
 "Aapko kaunsa topic sabse mushkil lagta hai?","Demo class WhatsApp")
add(D(12,19),"Reel (30 sec)","Student work","Student ki kahani (hook pehle, naam baad mein)","12th ke baad maine digital marketing kyun chuna?",
 ["Asli student ki 3 line ki kahani (permission ke saath)","Pehle hook, phir naam"],
 "Aap 12th ke baad kya soch rahe ho?","Comment + Demo class")
add(D(12,20),"Story Q&A + FB post","Engagement","Digital marketing ka koi bhi sawal poochho","Digital marketing ka koi bhi sawal poochho, hum jawab denge.",
 ["Question sticker lagayein","Agle din 3 sawalon ke jawab reel ya story mein"],
 "Apna sawal neeche likhein.","Comment")
add(D(12,21),"Reel (28 sec)","Education","Google Search Console kya hai","Apna blog ya portfolio banaya hai? Ye free tool batata hai log kaise aate hain.",
 ["Kaunse keyword se visit aaya","Website kitni baar dikhi aur kitne click mile","Average position kya hai","Website ko jodna free hai"],
 "Kya aapke paas apna portfolio ya blog hai?","Save + Share",
 ("Carousel (PDF)","Google Search Console is a free tool that shows how people find your website.\n\nIt shows:\n- Which keywords brought visits\n- How often your site appeared\n- How many clicks you got\n- Your average position\n\nIf you have a blog or portfolio, connect it today."))
add(D(12,22),"Carousel (7 slides)","Education","Students ke liye 5 free tools","Digital marketing seekhne ke liye 5 free tools.",
 ["Canva: design","Google Trends: kaunsa topic chal raha hai","Google Search Console: website ka data","Google Keyword Planner: keyword ideas (Google Ads account chahiye)","Google Analytics: website visitors"],
 "Aap kaunsa tool use karte ho?","Save + Share")
add(D(12,23),"Reel (28 sec)","Career info","Pehla freelancing client kaise milega","Pehla freelancing client door mat dhoondho.",
 ["Apni jaan-pehchaan ki dukaan ya business dekho","Unka Instagram page dekhkar 3 sudhar likho","Ek chhota kaam free mein karke dikhao","Kaam dikhega to baat aage badhegi"],
 "Kya aap freelancing shuru karna chahte ho?","Save + Share")
add(D(12,24),"Carousel (6 slides)","Career info","Resume mein digital marketing skills kaise likhein","Internship ke liye resume mein ye 4 cheezein likho.",
 ["Skills: SEO, ads, analytics, content, tools","Projects: link ke saath (portfolio ya page)","Results: asli numbers (reach, clicks) jo aapne khud kiye","Certificates ya course ka naam"],
 "Aapke resume mein kya kami hai?","Save + Share",
 ("Carousel (PDF)","4 things to add to your resume if you want a digital marketing internship:\n\n1. Skills: SEO, ads, analytics, content, tools\n2. Projects with links (portfolio or a page you managed)\n3. Real results you achieved (reach, clicks)\n4. Courses and certificates\n\nWhat is missing from your resume?"))
add(D(12,25),"Greeting (optional)","Engagement","Merry Christmas","HSIM ki taraf se Christmas ki shubhkamnayein.",
 ["1 image, HSIM logo, chhota wish. Zabardasti promotion na karein."],"","Like",None)
add(D(12,26),"Carousel (7 slides)","Career info","Portfolio kaise banayein (3 projects)","Internship chahiye? 3 projects ka portfolio banao.",
 ["Project 1: ek social media page ka content plan","Project 2: ek blog ya SEO article","Project 3: chhota ad campaign (mock ya asli)","Sabko ek jagah (Google Drive, Canva ya LinkedIn) rakho"],
 "Aap pehla project kaunsa banaoge?","Save + Share",
 ("Carousel (PDF)","Want a digital marketing internship? Build a portfolio with 3 projects:\n\n1. A content plan for a social media page\n2. A blog or SEO article\n3. A small ad campaign (mock or real)\n\nPut them in one place (Google Drive, Canva or LinkedIn) and share the link."))
add(D(12,27),"Reel (30 sec)","Student work","Classroom / lab ka asli din","HSIM ke classroom mein ek din.",
 ["Asli clip: live account par kaam, trainer ka session","Text: HSIM mein practical kaam hota hai"],
 "Aap kaunsa topic classroom mein dekhna chahte ho?","Follow + Demo class")
add(D(12,28),"Quiz (Story + FB post)","Engagement","Digital marketing quiz (5 sawal)","5 sawal. Kitne sahi aaye?",
 ["1. SEO ka full form?","2. CPC ka matlab?","3. Reach aur impressions mein fark?","4. Local SEO ke 3 factor?","5. Search intent ke 4 type?","Jawab agle din post karein"],
 "Apna score comment mein likhein.","Comment")
add(D(12,29),"Reel (28 sec)","Education","Instagram bio ko behtar kaise banayein","Aapka Instagram bio kya batata hai? 4 cheezein theek karo.",
 ["Name: wo keyword jisse log aapko dhoondhein","Bio: kya karte ho, 1 line mein","Link: ek hi, kaam ka","Highlights ya pinned posts: sabse achha kaam"],
 "Aapka bio kya hai? Comment karo.","Save + Share")
add(D(12,30),"Carousel (7 slides)","Education","2027 ke liye 5 digital skills","2027 mein ye 5 digital skills seekhna shuru karo.",
 ["AI tools ka sahi use","Short video editing","SEO aur search ke naye tareeke","Analytics (result padhna)","Personal branding","(Ye hamari list hai, aap apni bhi jod sakte hain)"],
 "Aap kaunsi skill seekhoge?","Save + Share",
 ("Text post","5 skills worth starting in 2027 (our view):\n\n1. Using AI tools well\n2. Short video editing\n3. SEO as search keeps changing\n4. Analytics\n5. Personal branding\n\nWhich one will you start with?"))
add(D(12,31),"Recap Reel + Poll","Engagement","2026 recap aur thank you","2026 mein humne kya seekha? Aap sabka shukriya.",
 ["Is saal ke 3 sabse zaroori topic","Students ka kaam (asli)","Poll: 2027 mein kya seekhna hai?"],
 "2027 mein aap kya seekhna chahte ho?","Comment + Follow",
 ("Text post","Thank you for a great 2026.\n\nOur students built real projects, our community kept asking questions and we kept learning.\n\nWhat do you want to learn in 2027?"))
add(D(1,1,2027),"Reel (30 sec)","Engagement","Naye saal ke 3 skill goals","Naya saal, nayi skill. Ye 3 goals banao.",
 ["Ek skill chuno (SEO, ads, social media ya AI)","Roz 30 minute do","Mahine mein ek chhota project banao"],
 "Aapka pehla goal kya hai?","Save + Comment")

# ---------- styling helpers ----------
FONT = "Arial"; thin = Side(style="thin", color="BBBBBB"); border = Border(left=thin, right=thin, top=thin, bottom=thin)
hdr = PatternFill("solid", fgColor="0A46AF"); yel = PatternFill("solid", fgColor="FFFF00")
pf = {"Education": "D9F2D9", "Career info": "CFE0FA", "Student work": "FFE6B3", "Course info": "FBD5E2", "AI": "E8DAF7", "Update": "FFF2CC", "Engagement": "E6E6E6"}
IG_TAGS = "#digitalmarketing #collegestudents #skills #seo #socialmediamarketing #hsim #[shehar]"
LI_TAGS = "#DigitalMarketing #SEO #CareerGrowth #Students #Skills"
FB_TAGS = "#DigitalMarketing #HSIM"
def head(ws, r, vals, widths):
    for j, v in enumerate(vals, 1):
        c = ws.cell(r, j, v); c.font = Font(name=FONT, bold=True, color="FFFFFF"); c.fill = hdr; c.border = border
        c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
        ws.column_dimensions[get_column_letter(j)].width = widths[j-1]
def title(ws, t, sub=None):
    ws["A1"] = t; ws["A1"].font = Font(name=FONT, size=15, bold=True, color="0A46AF")
    if sub: ws["A2"] = sub; ws["A2"].font = Font(name=FONT, size=10, color="555555")

wb = Workbook()

# ---- 1 Conclusion
ws = wb.active; ws.title = "Conclusion"
title(ws, "HSIM organic social media plan: Instagram, Facebook, LinkedIn", "Aadhar: competitors aur creators ka analysis (45 channels), HSIM YouTube channel ka analysis. Target audience: students aur college students.")
rows = [
 ("Excel analysis se kya mila", ""),
 ("Frequency", "Hindi competitors roz ya din mein kai post daalte hain (WsCube Tech din mein kai image posts, Alok Badatia haftay mein ~9, Ankur Warikoo ~9, Raj Shamani ~8). 45 mein se sirf 23 channels community mein active hain, baaki purane ya band hain. Regular rehna hi fark banata hai."),
 ("Format", "Sabse zyada image/poster (poster + 2-4 line caption + link), phir carousel, phir polls. Sirf text posts kam hain."),
 ("Kya reach laata hai", "Time-box wala seekhne ka vaada (Ahrefs 'Learn 80% of SEO in 14 Minutes' 29.9x), AI tool demo, khabar + solution, career/degree ka pain, comedy/relatable. Title mein kamai ka mauka (1.17x) aur career/job (1.08x) median se upar. 'Free' akela kamzor (0.76x)."),
 ("HSIM ke apne data se", "Achhe: 'Degree Alone Is Not Enough' (1.3K), 'Jetha Uncle Ki Advice' (1.2K), 'Career Banao With HSIM' (1.1K), 'Students actually kya karte hain' (1,067). Kamzor: testimonial jisme student ka naam pehle ho (4 se 23 views), aur sirf event promo (45 se 160)."),
 ("Is plan ka tareeka", "Education aur career info zyada, student ka kaam aur proof beech beech mein, aur selling bahut kam. Har post mein ek seekhne ki cheez, ek sawal aur ek save/share ka reason."),
 ("", ""),
 ("Content mix (pillars)", "Education 45%, Career info 20%, Student work 12%, Engagement 15%, AI/Update/Course info baaki."),
 ("", ""),
 ("Platform ke hisaab se", ""),
 ("Instagram", "Haftay mein 5 post (3 reels, 2 carousels) aur roz 2-3 Stories (poll, sawal, class ki photo). Hook pehli line mein, 5 se 8 hashtags."),
 ("Facebook", "Wahi Reels aur carousels daalein. Facebook par caption thoda lamba rakh sakte hain. Parents aur local logon tak pahunchne ke liye admission aur demo class ki post bhi yahin."),
 ("LinkedIn", "Haftay mein 2 se 3 post, English ya saral Hinglish. Students, naye graduates aur local business owners ke liye. Text post, PDF carousel aur poll. Company page ke saath trainers/founder apni profile se bhi share karein, personal profile ki post aksar zyada dekhi jaati hai (ye aam anubhav hai, HSIM par test karke dekhein)."),
 ("", ""),
 ("Zaroor dhyan rakhein", ""),
 ("Guarantee nahi", "Job, salary, placement, fees ya 'X% result' tabhi likhein jab proof ho. Reach ki guarantee koi plan nahi deta."),
 ("Students ki permission", "Student ka kaam, photo ya kahani daalne se pehle likhit/message mein permission lein."),
 ("Update wali post", "Google/Meta ki khabar official source se verify karke hi daalein."),
 ("Shehar", "[shehar] ki jagah Karnal ya Chandigarh likhein, jis branch ka post ho."),
 ("Syllabus", "Course info wali post mein HSIM ka asli syllabus likhein. Maine sirf aam 5 modules likhe hain."),
 ("Subscribers/Followers", "Weekly Tracker mein har Ravivar apne followers likhein, gain apne aap nikalega."),
]
for i, (a, b) in enumerate(rows, start=4):
    x = ws.cell(i, 1, a); y = ws.cell(i, 2, b)
    sec = a in ("Excel analysis se kya mila", "Platform ke hisaab se", "Zaroor dhyan rakhein") and b == ""
    x.font = Font(name=FONT, bold=True, color="0A46AF" if not sec else "FFFFFF"); y.font = Font(name=FONT)
    if sec: x.fill = hdr; y.fill = hdr
    for c in (x, y): c.alignment = Alignment(wrap_text=True, vertical="top")
    if b: ws.row_dimensions[i].height = max(30, 15 * (len(b) // 110 + 1))
ws.column_dimensions["A"].width = 26; ws.column_dimensions["B"].width = 120

# ---- 2 Calendar
cal = wb.create_sheet("30 Din Calendar")
title(cal, "30 din ka calendar: 3 Dec 2026 se 1 Jan 2027", "Har din: Instagram + Facebook ki post, aur kuch dino ki LinkedIn post (alag row). Peele columns aap bharein. Example: Status = Posted, Link = https://instagram.com/p/abc, Reach = 1200.")
CH = ["Date", "Din", "Platform", "Format", "Pillar", "Topic", "Hook (pehli line)", "Slides / main points", "Caption (copy karke daalein)", "CTA", "Hashtags", "Status", "Link (aap bharein)", "Reach / Likes (aap bharein)"]
CW = [12, 11, 16, 20, 14, 30, 44, 56, 70, 18, 34, 12, 26, 20]
head(cal, 4, CH, CW); cal.row_dimensions[4].height = 34
r = 5
for (d, fmt, pillar, topic, hook, pts, q, cta, li) in T:
    day = DAYS[d.weekday()]
    pts_txt = "\n".join(f"{i+1}. {p}" for i, p in enumerate(pts))
    bullets = "\n".join(f"- {p}" for p in pts)
    if pillar in ("Education", "Career info", "AI", "Course info", "Update"):
        cap = hook + "\n\n" + bullets
    elif pillar == "Engagement" and ("Quiz" in fmt or "Poll" in fmt):
        body = [p for p in pts if not p.lower().startswith(("jawab", "agla sawal"))]
        cap = hook + ("\n\n" + "\n".join((p if p[:2].rstrip(".").isdigit() else "- " + p) for p in body) if body else "")
    else:
        cap = hook
    if q: cap += "\n\n" + q
    if "Save" in cta: cap += "\nSave kar lo aur apne dost ko bhejo."
    if "Demo class" in cta: cap += f"\n\nStudent ho? Free demo class ke liye WhatsApp karein: {WA}"
    for plat, fm, txt, tags in (("Instagram + Facebook", fmt, cap, IG_TAGS + " (Facebook par sirf pehle 2-3)"),) + ((("LinkedIn", li[0], li[1], LI_TAGS),) if li else ()):
        vals = [d, day, plat, fm, pillar, topic, hook if plat != "LinkedIn" else txt.split("\n")[0], pts_txt if plat != "LinkedIn" else "Slides ke liye upar wale points use karein (English mein)", txt, cta, tags, "Baaki", None, None]
        for j, v in enumerate(vals, 1):
            c = cal.cell(r, j, v); c.font = Font(name=FONT, bold=(j == 3)); c.border = border; c.alignment = Alignment(wrap_text=True, vertical="top")
        cal.cell(r, 1).number_format = "dd mmm yyyy"
        cal.cell(r, 5).fill = PatternFill("solid", fgColor=pf.get(pillar, "FFFFFF"))
        if plat == "LinkedIn": cal.cell(r, 3).fill = PatternFill("solid", fgColor="CFE0FA")
        for j in (12, 13, 14): cal.cell(r, j).fill = yel
        cal.row_dimensions[r].height = 120 if plat == "LinkedIn" else 130
        r += 1
LAST = r - 1
dv = DataValidation(type="list", formula1='"Baaki,Ban raha hai,Posted"', allow_blank=False); cal.add_data_validation(dv); dv.add(f"L5:L{LAST+30}")
cal.freeze_panes = "D5"; cal.auto_filter.ref = f"A4:N{LAST}"

# ---- 3 Weekly tracker
wt = wb.create_sheet("Weekly Tracker")
title(wt, "Haftay ka tracker: kitna post hua aur followers kitne badhe", "Neele cells input hain. Posted ginti calendar ke Status se apne aap aati hai. Har Ravivar followers likhein.")
head(wt, 4, ["Hafta", "Shuru", "Khatam", "Posts planned", "Posts done", "Instagram followers (Ravivar)", "IG gain", "Facebook followers", "FB gain", "LinkedIn followers", "LinkedIn gain"], [24, 13, 13, 14, 12, 20, 11, 18, 11, 18, 14])
weeks = [("Hafta 1 (3-6 Dec)", D(12,3), D(12,6)), ("Hafta 2 (7-13 Dec)", D(12,7), D(12,13)), ("Hafta 3 (14-20 Dec)", D(12,14), D(12,20)),
         ("Hafta 4 (21-27 Dec)", D(12,21), D(12,27)), ("Hafta 5 (28 Dec-1 Jan)", D(12,28), D(1,1,2027))]
CAL = "'30 Din Calendar'"
for i, (nm, a, b) in enumerate(weeks):
    rr = 5 + i
    f_plan = f'=COUNTIFS({CAL}!$A$5:$A${LAST+30},">="&$B{rr},{CAL}!$A$5:$A${LAST+30},"<="&$C{rr})'
    f_done = f'=COUNTIFS({CAL}!$A$5:$A${LAST+30},">="&$B{rr},{CAL}!$A$5:$A${LAST+30},"<="&$C{rr},{CAL}!$L$5:$L${LAST+30},"Posted")'
    vals = [nm, a, b, f_plan, f_done, None, (f"=IF(F{rr}=\"\",\"\",F{rr}-F{rr-1})" if i else "Pehla hafta (start)"), None, (f"=IF(H{rr}=\"\",\"\",H{rr}-H{rr-1})" if i else "Pehla hafta (start)"), None, (f"=IF(J{rr}=\"\",\"\",J{rr}-J{rr-1})" if i else "Pehla hafta (start)")]
    for j, v in enumerate(vals, 1):
        c = wt.cell(rr, j, v); c.font = Font(name=FONT); c.border = border; c.alignment = Alignment(horizontal="center" if j > 1 else "left")
    wt.cell(rr, 2).number_format = "dd mmm yyyy"; wt.cell(rr, 3).number_format = "dd mmm yyyy"
    for j in (6, 8, 10): wt.cell(rr, j).fill = yel
tr = 5 + len(weeks)
wt.cell(tr, 1, "Kul"); wt.cell(tr, 4, f"=SUM(D5:D{tr-1})"); wt.cell(tr, 5, f"=SUM(E5:E{tr-1})")
for j in range(1, 12):
    c = wt.cell(tr, j); c.font = Font(name=FONT, bold=True); c.border = border
wt.cell(tr + 2, 1, "Example (yellow): Instagram followers Hafta 1 = 850, Hafta 2 = 900 to gain = 50.").font = Font(name=FONT, italic=True, size=9)

# ---- 4 Rules
ru = wb.create_sheet("Rules aur Hashtags")
title(ru, "Har post ke niyam, hashtags aur CTA")
head(ru, 3, ["Cheez", "Kya karein"], [30, 120])
rules = [
 ("Pehli line (hook)", "Pehli line mein sawal ya wada. 'Hello dosto' ya apna intro nahi. Reel mein hook pehle 3 second mein, carousel mein pehli slide par."),
 ("Carousel", "1 slide = 1 baat, bada text, HSIM ka neela aur pink, logo kone mein. Pehli slide hook, aakhri slide par 'Save karo + dost ko bhejo'."),
 ("Reel", "25 se 30 sec, Hindi subtitle, har 3-5 sec mein cut, pehle frame par bada text."),
 ("Caption", "Hook, 3-4 points, ek sawal, aur save/share ki line. Course ka pitch sirf Course info aur Student work wali posts mein."),
 ("CTA", "Zyadatar 'Save + Share' aur 'Comment'. Demo class ka WhatsApp sirf Course info/student posts mein: +91-90530-70530."),
 ("Instagram hashtags", "5 se 8, topic se judey: #digitalmarketing #collegestudents #skills #seo #socialmediamarketing #hsim #[shehar]"),
 ("Facebook hashtags", "2 se 3: #DigitalMarketing #HSIM"),
 ("LinkedIn hashtags", "3 se 5: #DigitalMarketing #SEO #CareerGrowth #Students #Skills"),
 ("Comments", "Pehle 1 ghante mein har comment ka jawab dein."),
 ("Stories", "Roz 2-3: poll, question sticker, classroom ki photo. Har post ko story par share karein."),
 ("Cross-post", "Reel ko Facebook par bhi Reel ke roop mein daalein. LinkedIn ke liye English version alag likhein."),
 ("Timing (andaza)", "Instagram shaam 7-9, Facebook dopahar 12 aur raat 8, LinkedIn subah 9-10. 2 hafte baad apne Insights se badlein."),
 ("Ravivar check", "Kaunsi post par sabse zyada reach, saves aur shares aaye? Waise hi topic aur banayein. Naye followers kitne aaye?"),
 ("Allowed nahi", "Fake claim, doosre ka content bina permission, student ki photo bina permission."),
]
for i, (a, b) in enumerate(rules, start=4):
    for j, v in enumerate((a, b), 1):
        c = ru.cell(i, j, v); c.font = Font(name=FONT, bold=(j == 1)); c.border = border; c.alignment = Alignment(wrap_text=True, vertical="top")
    ru.row_dimensions[i].height = 32
wb.save("HSIM_Social_Media_30_Day_Plan.xlsx"); print("saved", len(T), "days;", LAST - 4, "rows")
