from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BLUE = RGBColor(0x0A, 0x46, 0xAF); PINK = RGBColor(0xD7, 0x1E, 0x5A)
doc = Document()
sec = doc.sections[0]; sec.left_margin = sec.right_margin = Cm(2); sec.top_margin = sec.bottom_margin = Cm(1.8)
st = doc.styles["Normal"]; st.font.name = "Arial"; st.font.size = Pt(11)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
for name, size, color in (("Heading 1", 16, BLUE), ("Heading 2", 13, PINK)):
    h = doc.styles[name]; h.font.name = "Arial"; h.font.size = Pt(size); h.font.bold = True; h.font.color.rgb = color
    h.element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")

def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr(); shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), hexcolor); tcPr.append(shd)

def para(text="", bold=False, italic=False, size=None, color=None, after=4):
    p = doc.add_paragraph(); r = p.add_run(text); r.bold = bold; r.italic = italic
    if size: r.font.size = Pt(size)
    if color: r.font.color.rgb = color
    p.paragraph_format.space_after = Pt(after); return p

def labeled(label, text):
    p = doc.add_paragraph(); a = p.add_run(label + " "); a.bold = True; a.font.color.rgb = BLUE
    p.add_run(text); p.paragraph_format.space_after = Pt(3); return p

t = doc.add_paragraph(); r = t.add_run("HSIM: Students ke liye 10 Educational Reel Scripts"); r.bold = True; r.font.size = Pt(20); r.font.color.rgb = BLUE
para("Instagram aur Facebook ke liye. Target audience: students aur college students. Digital marketing course ke topics par, organic reach ke liye. Har script 25-30 second ki hai.", italic=True, color=RGBColor(0x55,0x55,0x55), after=8)

doc.add_heading("Target audience: students aur college students", level=1)
for s_ in (
 "Umar: 17 se 24 saal. 12th ke baad ke students, college ke pehle se final year tak, aur naya graduate.",
 "Bhasha: Hinglish, dost jaisi, chhote vaakya. 'Aap' ya 'tum' ek hi rakhein.",
 "Unke sawal: degree ke saath kaunsi skill seekhein, internship aur resume, pocket money ya freelancing, ChatGPT ka sahi use, aur 12th/graduation ke baad kya karein.",
 "Examples college life se: hostel, canteen, college fest, assignment, dost ka business, portfolio.",
 "Share aur comment badhane ke liye: 'ye apne final year wale dost ko bhejo', 'aap kaunse year mein ho?'.",
 "Presenter: ek young trainer ya HSIM ka student. Shooting campus, classroom ya lab mein, jo asli ho.",
): doc.add_paragraph(s_, style="List Bullet")

doc.add_heading("Pehle ye padhein", level=1)
for s in (
 "Har script ka format: Hook (3 sec), Samjhao (20 sec), Takeaway (5 sec).",
 "Definitions aur formulas standard marketing ke hain. Jo rupaye ke numbers hain wo sirf example hain, aur reel mein bhi 'example' bolna hai.",
 "Google Ads, Meta aur Search Console ke screens badalte rehte hain. Screen recording karte waqt jo abhi dikhe wahi dikhayein.",
 "Koi guarantee (job, salary, placement, fees) tabhi bolein jab uska proof ho.",
 "Reach ki guarantee kisi script mein nahi hoti. Pehle 5 se 7 reels daal kar dekhein ki kaunsi zyada dekhi gayi.",
): doc.add_paragraph(s, style="List Bullet")

scripts = [
 ("Digital marketing ke 4 hisse",
  "Aap roz Instagram chalate ho. Par iske peeche ka kaam kya hai, jaante ho?",
  "Isi kaam ko digital marketing kehte hain, aur ye 4 hisson mein hota hai. Ek, SEO: Google par upar aana. Do, paid ads: paise dekar ad dikhana. Teen, social media marketing: Instagram aur Facebook par brand banana. Chaar, content marketing: kaam ke videos se bharosa banana.",
  "Business ko inka mix chahiye, aur aapko ye sab skills aani chahiye. Save kar lo.",
  "4 card, har ek par ek icon. Peeche college campus ya hostel ka shot.",
  "Aap abhi kaunse year mein ho? Comment karo."),
 ("SEO ke 3 hisse",
  "Aapka blog ya project Google par kyun nahi dikhta? Pehle SEO ke 3 hisse samjho.",
  "On-page: website ke andar ka kaam, jaise title, heading aur content. Off-page: website ke bahar ka kaam, yaani doosri websites se link, jise backlink kehte hain. Technical: website tez chale, mobile par theek dikhe, aur Google use padh sake.",
  "Teeno chahiye. Ek bhi kamzor ho to rank mushkil hota hai.",
  "On-page / Off-page / Technical, teen column.",
  "Aapne kabhi blog ya website banayi hai? Comment karo."),
 ("Google par 4 tarah ke search",
  "Aap Google par 'notes' search karte ho ya 'best course'? Ye dono alag tarah ke search hain.",
  "Search 4 tarah ke hote hain. Ek, jaanne ke liye, jaise 'SEO kya hai'. Do, kisi brand ko dhoondhne ke liye, jaise 'HSIM Karnal'. Teen, compare karne ke liye, jaise 'best digital marketing course'. Chaar, khareedne ke liye, jaise 'course fees near me'.",
  "Har search ke liye alag tarah ka content chahiye. Isse search intent kehte hain.",
  "Google search bar mein 4 example type hote hue.",
  "Aap sabse zyada kaunsa search karte ho? Comment karo."),
 ("Google Ads kaise kaam karta hai",
  "Google Ads mein jo sabse zyada paisa de, wahi jeetta hai? Galat.",
  "Aap tab paise dete ho jab koi ad par click kare, ise pay per click kehte hain. Ad kahan dikhega ye sirf bid se nahi, quality se bhi tay hota hai: ad kitna relevant hai, aur click ke baad ka page kaisa hai.",
  "Isliye chhota budget aur achha ad bhi kaam kar sakta hai. Students ke liye practice ka achha tareeka.",
  "'BID + QUALITY' ka card.",
  "Kya aapne kabhi koi ad par click kiya hai? Comment karo."),
 ("Ad ka result padhna: CTR, CPC, CPA",
  "Dost ki dukaan ke ad par Rs 1,000 lagaye. Result achha tha ya bura? Ye 3 numbers batayenge.",
  "Example: ad 10,000 logon ko dikha aur 100 ne click kiya. Click ka rate, yaani CTR, 1 percent. Rs 1,000 mein 100 click, to ek click Rs 10 ka, ise CPC kehte hain. Un 100 mein se 5 ne enquiry ki, to ek enquiry Rs 200 ki padi, ise CPA kehte hain.",
  "Ye sirf example hai. Aapke numbers alag honge. Save kar lo.",
  "Har number par formula: CTR = clicks / impressions, CPC = kharcha / clicks, CPA = kharcha / enquiry.",
  "Ye save karo, exam ki tarah yaad rakhna hai. Kaunsa number samajh nahi aaya?"),
 ("Reach, Impressions, Engagement",
  "Reel par 5,000 views aaye, par followers nahi badhe? Reach aur impressions ka fark samjho.",
  "Reach: kitne alag logon ne dekha. Impressions: kitni baar dikha, ek hi insaan ne 3 baar dekha to 3 gine jaate hain. Engagement: like, comment, share aur save. To reach 1,000 ho sakta hai aur impressions 1,800.",
  "Sirf likes nahi, reach aur saves dekho.",
  "Ek insaan ke 3 baar dekhne ka animation.",
  "Aapki sabse zyada views wali reel par kitne views gaye? Comment karo."),
 ("Marketing funnel",
  "Aap phone ya course seedha nahi khareedte, pehle reviews dekhte ho. Marketing isi par chalti hai.",
  "Customer 3 stage se guzarta hai. Pehla, Awareness: use pata chalta hai, reel ya video se. Doosra, Consideration: wo sochta hai, reviews aur comparison dekhta hai. Teesra, Conversion: faisla leta hai, demo class ya offer par.",
  "Har stage ke liye alag content banao.",
  "Neeche ki taraf patla hota funnel.",
  "Aap kuch khareedne se pehle kya dekhte ho? Comment karo."),
 ("Local SEO: Google Maps par upar kaise aayein",
  "Aap 'coaching near me' search karte ho to pehla wala upar kaise aata hai?",
  "Google Maps par upar aane ke Google ke 3 factor hain. Relevance: aap search se kitne match karte ho, sahi category aur description. Distance: customer se kitne paas ho. Prominence: aap kitne jaane-maane ho, reviews, website aur mentions se.",
  "Business profile poori bharo, photos daalo aur reviews badhao. Ye skill kisi bhi local business ke kaam aati hai.",
  "Google Maps ka screen recording.",
  "Aapke area ki kaunsi dukaan ya cafe Maps par upar dikhta hai? Comment karo."),
 ("ChatGPT se achha jawab lene ka formula",
  "ChatGPT se caption ya assignment ka idea mangte ho aur jawab bekaar aata hai?",
  "Prompt mein 4 cheezein daalo: Role, Task, Context, Format. Jaise: 'Tum ek digital marketer ho. College fest ke liye 3 Instagram captions likho. Audience college students hain. Hindi mein, chhote'.",
  "Jitna saaf prompt, utna achha jawab. Isse save kar lo.",
  "ChatGPT mein ye prompt type hote hue, aur jawab.",
  "Aap ChatGPT se sabse zyada kya poochte ho? Comment karo."),
 ("Google Search Console kya hai",
  "Apna blog ya portfolio banaya hai? Ye free tool batata hai log kaise aate hain.",
  "Google Search Console mein dikhta hai kaunse keyword se visit aaya, kitni baar website dikhi, kitne click mile, aur average position kya hai. Website ko isse jodna free hai.",
  "Portfolio banane wale har student ko ye use karna chahiye.",
  "Search Console ka asli screen (apni website ka).",
  "Kya aapke paas apna portfolio ya blog hai? Comment karo."),
]
for i, (title, hook, teach, take, screen, ask) in enumerate(scripts, 1):
    doc.add_heading(f"Script {i}: {title}", level=2)
    tbl = doc.add_table(rows=5, cols=2); tbl.style = "Table Grid"; tbl.autofit = False
    tbl.columns[0].width = Cm(3.8); tbl.columns[1].width = Cm(13.2)
    rows = (("Hook (0-3 sec)", hook), ("Samjhao (3-23 sec)", teach), ("Takeaway (23-28 sec)", take), ("Comment ka sawal", ask), ("Screen par", screen))
    for ri, (a, b) in enumerate(rows):
        c0, c1 = tbl.rows[ri].cells; c0.width = Cm(3.8); c1.width = Cm(13.2)
        c0.text = ""; r0 = c0.paragraphs[0].add_run(a); r0.bold = True; r0.font.color.rgb = BLUE; shade(c0, "EEF3FB")
        c1.text = b
    doc.add_paragraph().paragraph_format.space_after = Pt(2)

doc.add_heading("Har reel ke saath", level=1)
for s in (
 "Caption: 3-4 line mein wahi baat dobara, ek sawal, aur 5 se 8 hashtags (#digitalmarketing #collegestudents #skills #seo #googleads #hsim #[shehar]).",
 "Pinned comment: Student ho? HSIM ke digital marketing course aur free demo class ki jaankari ke liye WhatsApp karein: +91-90530-70530",
 "Chehra: ek hi insaan baar-baar bole, taaki log pehchanein.",
 "Text: jo bol rahe ho wahi screen par bhi likha ho. Hindi subtitle lagayein.",
 "Pehla frame: hook wali line bade text mein, koi intro nahi.",
 "Posting: haftay mein 4 reels. Facebook par bhi Reel ke roop mein daalein. Pehle 1 ghante mein comments ka jawab dein.",
): doc.add_paragraph(s, style="List Bullet")
doc.save("HSIM_Educational_Reel_Scripts.docx"); print("saved")
