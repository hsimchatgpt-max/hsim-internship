import re
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BLUE = RGBColor(0x0A, 0x46, 0xAF); PINK = RGBColor(0xD7, 0x1E, 0x5A)
doc = Document(); sec = doc.sections[0]
sec.left_margin = sec.right_margin = Cm(2); sec.top_margin = sec.bottom_margin = Cm(1.8)
st = doc.styles["Normal"]; st.font.name = "Arial"; st.font.size = Pt(11); st.element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
for name, size, color in (("Heading 1", 16, BLUE), ("Heading 2", 13, PINK)):
    h = doc.styles[name]; h.font.name = "Arial"; h.font.size = Pt(size); h.font.bold = True; h.font.color.rgb = color
    h.element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr(); shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), hexcolor); tcPr.append(shd)
def bullets(items):
    for s in items: doc.add_paragraph(s, style="List Bullet")
def table(rows):
    tbl = doc.add_table(rows=len(rows), cols=2); tbl.style = "Table Grid"; tbl.autofit = False
    tbl.columns[0].width = Cm(3.8); tbl.columns[1].width = Cm(13.2)
    for ri, (a, b) in enumerate(rows):
        c0, c1 = tbl.rows[ri].cells; c0.width = Cm(3.8); c1.width = Cm(13.2)
        c0.text = ""; r0 = c0.paragraphs[0].add_run(a); r0.bold = True; r0.font.color.rgb = BLUE; shade(c0, "EEF3FB"); c1.text = b
    doc.add_paragraph().paragraph_format.space_after = Pt(2)

t = doc.add_paragraph(); r = t.add_run("HSIM page: sirf information wala organic content (koi pitch nahi)"); r.bold = True; r.font.size = Pt(19); r.font.color.rgb = BLUE
p = doc.add_paragraph(); r = p.add_run("Digital marketing ki jaankari se audience ka bharosa banana. Instagram, Facebook, LinkedIn. Audience: students aur beginners."); r.italic = True; r.font.color.rgb = RGBColor(0x55,0x55,0x55)

doc.add_heading("Is content ke niyam", level=1)
bullets([
 "Koi course, fees, demo class, admission, WhatsApp number ya 'HSIM mein aao' nahi. Sirf seekhne ki cheez.",
 "HSIM ka logo ya handle sirf chhote kone mein rahe. Brand ka naam pitch ke roop mein bola nahi jaata.",
 "Har post ek hi baat sikhaye, simple example ke saath, aur ek aisi cheez ho jo log save ya share karein.",
 "Bharosa badhane ke liye: jahan sambhav ho, caption mein official source likhein (Google ya Meta ka help page).",
 "Rupaye ke numbers example hain, wahi bolein. Jo cheez pakki nahi, use pakka na batayein.",
 "CTA sirf: Save karo, dost ko bhejo, comment karo, aur 'aur tips ke liye follow karo'.",
 "Ek hi presenter baar-baar bole, taaki log chehra pehchanein aur trust bane.",
 "Har script ~70 se 85 shabd ki hai, jo bolne par 25-30 second hoti hai (andaaza ~2.8 shabd per second).",
])

S = [
 ("Digital marketing ke 4 hisse", "Aap roz Instagram chalate ho. Iske peeche 4 cheezein kaam karti hain.",
  "Ek, SEO: Google par search karne par aapki website ko upar laana. Do, paid ads: paise dekar Google ya Instagram par ad dikhana. Teen, social media marketing: Instagram aur Facebook par page chalakar audience banana. Chaar, content marketing: kaam ke videos aur posts se bharosa jeetna.",
  "Business ko inka mix chahiye. Save kar lo, aur aur tips ke liye follow karo.", "4 card, har ek par ek icon.", "Aam marketing ki jaankari", "Aap kaunsa hissa sabse pehle seekhna chahte ho?"),
 ("SEO ke 3 hisse", "Aapka blog ya website Google par kyun nahi dikhta? Pehle SEO ke 3 hisse samjho.",
  "On-page: website ke andar ka kaam, jaise title, heading aur content. Off-page: doosri websites se aapki website par link, jise backlink kehte hain, jo Google ko bharosa dikhata hai. Technical: website tez chale, mobile par theek dikhe, aur Google use padh sake.",
  "Teeno chahiye. Ek bhi kamzor ho to Google par upar aana mushkil hota hai. Save kar lo.", "On-page / Off-page / Technical, teen column. Ek asli website ka example.", "Google Search Central (SEO Starter Guide)", "Aapne kabhi blog ya website banayi hai?"),
 ("Google par 4 tarah ke search", "Aap Google par 'notes' search karte ho ya 'best laptop'? Ye dono alag tarah ke search hain.",
  "Search 4 tarah ke hote hain. Ek, jaanne ke liye, jaise 'SEO kya hai'. Do, kisi brand ko dhoondhne ke liye, jaise 'Nike shoes'. Teen, compare karne ke liye, jaise 'best laptop under 50000'. Chaar, khareedne ke liye, jaise 'laptop price near me'. Jo 'kaise' search karta hai use tips chahiye, khareedne wale ko price.",
  "Har search ke liye alag content chahiye. Isse search intent kehte hain. Save kar lo.", "Google search bar mein 4 example type hote hue.", "Aam SEO ki jaankari", "Aap sabse zyada kaunsa search karte ho?"),
 ("Google Ads kaise kaam karta hai", "Google Ads mein jo sabse zyada paisa de, wahi jeetta hai? Galat.",
  "Aap tab paise dete ho jab koi ad par click kare, ise pay per click kehte hain. Ad kahan dikhega ye bid ke saath quality se bhi tay hota hai: ad kitna relevant hai, aur click ke baad ka page kaisa hai. Jo ad search karne wale ke kaam ka lagta hai, wahi achha chalta hai.",
  "Isliye chhota budget aur achha ad bhi kaam kar sakta hai. Save kar lo.", "'BID + QUALITY' ka card.", "Google Ads Help (Ad Rank)", "Kya aapne kabhi kisi ad par click kiya hai?"),
 ("CTR, CPC, CPA ek example se", "Dost ki dukaan ke ad par Rs 1,000 lagaye. Result achha tha ya bura?",
  "Example: ad 10,000 logon ko dikha aur 100 ne click kiya. Click rate, yaani CTR, 1 percent. Rs 1,000 mein 100 click, to ek click Rs 10 ka, yaani CPC. 5 logon ne enquiry ki, to ek enquiry Rs 200 ki padi, yaani CPA.",
  "Ye teen numbers batate hain ki ad ka paisa kahan ja raha hai. Ye sirf example hai. Save kar lo.", "Har number par formula: CTR = clicks / impressions, CPC = kharcha / clicks, CPA = kharcha / enquiry.", "Aam advertising ka hisaab (formula)", "Kaunsa number samajh nahi aaya?"),
 ("Reach, Impressions, Engagement", "Reel par 5,000 views aaye, par followers nahi badhe? Reach aur impressions ka fark samjho.",
  "Reach: kitne alag logon ne dekha. Impressions: kitni baar dikha, ek hi insaan ne 3 baar dekha to 3 gine jaate hain. Engagement: like, comment, share aur save. To reach 1,000 ho sakta hai aur impressions 1,800. Isliye dono dekhna zaroori hai.",
  "Sirf likes nahi, reach aur saves bhi dekho. Jo reel zyada save ho, wahi kaam ki hai. Save kar lo.", "Ek insaan ke 3 baar dekhne ka animation.", "Instagram ya Meta Business Help", "Aapki sabse zyada views wali reel par kitne views gaye?"),
 ("Marketing funnel", "Aap phone ya shoes seedha nahi khareedte, pehle reviews dekhte ho. Marketing isi par chalti hai.",
  "Customer 3 stage se guzarta hai. Awareness: use pata chalta hai, reel ya video se. Consideration: wo reviews dekhta hai aur 2-3 options compare karta hai. Conversion: offer dekhkar faisla leta hai. Isliye sirf 'abhi khareedo' wali post kaam nahi karti. Har stage par customer ko alag cheez chahiye.",
  "Har stage ke liye alag content banao. Save kar lo.", "Neeche ki taraf patla hota funnel, teen stage par teen card.", "Aam marketing ka framework", "Aap kuch khareedne se pehle kya dekhte ho?"),
 ("Local SEO: Google Maps par upar kaise aayein", "Aap 'cafe near me' search karte ho to pehla wala upar kaise aata hai?",
  "Google Maps par upar aane ke 3 factor hain, jo Google khud batata hai. Relevance: aapki category aur description search se kitni milti hai. Distance: search karne wale se aap kitne paas ho. Prominence: reviews, website aur mentions se aap kitne jaane-maane ho.",
  "Sabse aasaan kadam: Business Profile poori bharo, photos daalo aur reviews badhao. Save kar lo.", "Google Maps ka screen recording, teen factor par teen text card.", "Google Business Profile Help", "Aapke area ki kaunsi dukaan Maps par upar dikhti hai?"),
 ("Google Search Console kya hai", "Apna blog ya website banaya hai? Ye free tool batata hai log kaise aate hain.",
  "Ye Google ka official free tool hai. Isme dikhta hai kaunse keyword se visit aaya, website kitni baar dikhi, kitne click mile, aur average position kya hai. Aapko bas apni website ko verify karna hota hai. Isse pata chalta hai ki log kis sawal ke saath aapki website par aa rahe hain.",
  "Website wale har insaan ko ye use karna chahiye. Save kar lo.", "Search Console ka asli screen, har number par highlight.", "Google Search Console Help", "Kya aapke paas apna blog ya website hai?"),
 ("ChatGPT se achha jawab lene ka formula", "ChatGPT se caption ya idea mangte ho aur jawab bekaar aata hai?",
  "Prompt mein 4 cheezein daalo: Role, Task, Context, Format. Jaise: 'Tum ek digital marketer ho. College fest ke liye 3 Instagram captions likho. Audience college students hain. Hindi mein, chhote'. Jitna saaf prompt, utna kaam ka jawab. Aur jawab ko ek baar khud padh kar theek zaroor karo.",
  "Role, Task, Context, Format. Isse jawab zyada kaam ka aata hai. Save kar lo.", "ChatGPT mein ye prompt type hote hue, aur jawab.", "Aam prompt-writing ka tareeka", "Aap ChatGPT se sabse zyada kya poochte ho?"),
 ("Instagram bio ko behtar kaise banayein", "Aapka Instagram bio kya batata hai? 4 cheezein theek karo.",
  "Ek, name mein wo keyword daalo jisse log aapko dhoondhein, jaise 'Riya | Digital Marketer'. Do, bio mein 1 line mein batao aap kya karte ho aur kiske liye. Teen, link ek hi rakho, kaam ka. Chaar, highlights mein apna sabse achha kaam dikhao.",
  "Ye sirf 5 minute ka kaam hai, aur isse profile par aane wale ko pehle hi second mein samajh aa jaata hai aap kya karte ho. Save kar lo.", "Ek Instagram profile ka before aur after, har point par highlight.", "Instagram Help Center", "Aapka bio kya hai?"),
 ("Meta Ads: pehle objective chuno", "Instagram par ad chalane se pehle sabse zaroori sawal: aapko chahiye kya?",
  "Meta Ads mein pehle objective chunna padta hai. Awareness: zyada logon tak naam pahunchana. Traffic: website par visitor laana. Engagement: likes, comments aur messages. Leads: enquiry ka form. Sales: seedha bikri. Objective jaisa hoga, Meta ad ko usi tarah ke logon ko dikhayega. Galat objective chunoge to paisa kharch hoga par kaam ka result nahi milega.",
  "Pehle goal tay karo, phir ad banao. Save kar lo.", "5 objective ke 5 card, har ek par ek icon.", "Meta Business Help Center (Ad objectives)", "Aapka goal kya hota: naam ya bikri?"),
 ("Content pillars: page par kya post karein", "Page par roz kya post karein? Ye 4 type ke post baari baari daalo.",
  "Ek, seekhne wali post, jaise tips. Do, kaam dikhane wali post, jaise project ya example. Teen, logon se baat karne wali post, jaise poll ya sawal. Chaar, news ya update. Isse page ek jaisa nahi lagta aur logon ko har baar kuch naya milta hai.",
  "Isse content pillars kehte hain. Isse planning bhi aasaan hoti hai. Save kar lo.", "4 card, har ek par ek icon aur ek example post.", "Aam content marketing ka framework", "Aapka page kaunsa type zyada daalta hai?"),
 ("Website par log kahan se aate hain", "Aapki website par log kahan se aate hain? 5 raaste hote hain.",
  "Organic search: Google se. Direct: seedha website khol kar. Referral: kisi aur website ke link se. Social: Instagram ya Facebook se. Paid: ad se. Google Analytics mein ye alag alag dikhte hain, jisse pata chalta hai kaunsa raasta kaam kar raha hai.",
  "Jo raasta kaam kare, usi par zyada dhyan do, aur jo kamzor ho use theek karo. Save kar lo.", "5 raaste par 5 arrow, ek website ki taraf.", "Google Analytics Help", "Aapki website par sabse zyada log kahan se aate hain?"),
 ("Digital marketing ke 3 jhooth", "Digital marketing matlab sirf Instagram chalana? Ye 3 jhooth hain.",
  "Jhooth ek: sirf reels banana hota hai. Sach: Google, ads aur data bhi hota hai. Jhooth do: ek baar seekho, kaam khatam. Sach: platform badalte rehte hain. Jhooth teen: sirf creative log kar sakte hain. Sach: planning aur analytics wale bhi chahiye.",
  "Aur kaunsa jhooth suna hai? Neeche comment karo. Ye dost ko bhejo jo yahi sochta hai. Save kar lo.", "Teen jhooth par 'X', teen sach par 'tick'.", "Aam marketing ki jaankari", "Aur kaunsa jhooth suna hai?"),
]
doc.add_heading("15 Reel scripts (25-30 sec)", level=1)
for i, (title, hook, teach, take, screen, src, ask) in enumerate(S, 1):
    doc.add_heading(f"Reel {i}: {title}", level=2)
    table([("Hook (0-3 sec)", hook), ("Samjhao (3-23 sec)", teach), ("Takeaway (23-28 sec)", take), ("Screen par", screen), ("Source (caption mein likhein)", src), ("Comment ka sawal", ask)])

doc.add_heading("5 Carousel / post (slide by slide, bina pitch)", level=1)
C = [
 ("SEO beginner checklist (6 slides)", ["Slide 1: SEO shuru kar rahe ho? Ye 5 cheezein pehle theek karo.", "Slide 2: Har page ka ek saaf title likho.", "Slide 3: Page ka heading aur content search karne wale ke sawal ka jawab de.", "Slide 4: Website mobile par tez chale.", "Slide 5: Doosri achhi websites se link (backlink) kamao.", "Slide 6: Search Console se roz ya haftay mein check karo. Save karo aur dost ko bhejo."]),
 ("Ads ki bhasha: 6 shabd jo har beginner ko aane chahiye (7 slides)", ["Slide 1: Ad ka result samajhna hai? Ye 6 shabd jaano.", "Slide 2: Impressions: ad kitni baar dikha.", "Slide 3: Reach: kitne alag logon ko dikha.", "Slide 4: CTR: click rate = clicks / impressions.", "Slide 5: CPC: ek click ka kharcha = kharcha / clicks.", "Slide 6: CPA: ek result ka kharcha = kharcha / results. ROAS: ad par lagaye paise se kitni bikri.", "Slide 7: Save karo, jab ad chalao tab kaam aayega."]),
 ("5 free tools digital marketing ke liye (7 slides)", ["Slide 1: Digital marketing seekhne ke liye 5 free tools.", "Slide 2: Canva: design aur poster.", "Slide 3: Google Trends: kaunsa topic chal raha hai.", "Slide 4: Google Search Console: website ka data.", "Slide 5: Google Keyword Planner: keyword ideas (Google Ads account chahiye).", "Slide 6: Google Analytics: website par visitors.", "Slide 7: Save karo aur ek ek karke try karo."]),
 ("Instagram reel ke 4 numbers jo dekhne chahiye (6 slides)", ["Slide 1: Reel par views aaye, par kya wo kaam ki thi? Ye 4 numbers dekho.", "Slide 2: Reach: kitne alag logon ne dekha.", "Slide 3: Watch time: log kitni der dekhte hain.", "Slide 4: Shares: kitne logon ne kisi ko bheji.", "Slide 5: Saves: kitne logon ne baad ke liye save ki.", "Slide 6: Jo reel zyada share ya save hui, usi tarah ki aur banao."]),
 ("Ek mahine ka content plan kaise banayein (6 slides)", ["Slide 1: Page ke liye ek mahine ka plan 5 steps mein.", "Slide 2: Step 1: 4 content pillars chuno (seekhna, kaam, baat-cheet, news).", "Slide 3: Step 2: Haftay mein kitne post kar sakte ho, wahi tay karo.", "Slide 4: Step 3: Har pillar ke 5 topic likho.", "Slide 5: Step 4: Din tay karo, jaise Somvar tips, Budhvar poll.", "Slide 6: Step 5: Haftay ke end mein dekho kya chala. Save karo."]),
]
for title, slides in C:
    doc.add_heading(title, level=2)
    bullets(slides)

doc.add_heading("4 hafte ka posting plan (haftay mein 5 post)", level=1)
table([
 ("Hafta 1", "Reel 1 (4 hisse), Carousel 1 (SEO checklist), Reel 2 (SEO ke 3 hisse), Reel 3 (4 tarah ke search), Poll/story: SEO ya Google Ads?"),
 ("Hafta 2", "Reel 4 (Google Ads), Carousel 2 (Ads ki bhasha), Reel 5 (CTR, CPC, CPA), Reel 6 (Reach vs impressions), Quiz story: myth ya fact"),
 ("Hafta 3", "Reel 7 (funnel), Carousel 3 (5 free tools), Reel 8 (Local SEO), Reel 9 (Search Console), Q&A story: digital marketing ka sawal"),
 ("Hafta 4", "Reel 10 (ChatGPT formula), Carousel 4 (reel ke 4 numbers), Reel 11 (Instagram bio), Reel 12 (Meta Ads objective), Reel 13 (content pillars)"),
 ("Aage", "Reel 14 (traffic sources), Reel 15 (3 jhooth), Carousel 5 (content plan), aur phir naye topic: email marketing, personal branding, e-commerce SEO."),
])

doc.add_heading("Caption ka template (bina pitch)", level=1)
doc.add_paragraph("Pehli line: wahi hook.\nDoosri se chauthi line: 3 point mein wahi jaankari.\nAakhri line: ek sawal.\nPhir: Source: [official page ka naam].\nPhir: Save karo aur dost ko bhejo. Aur digital marketing tips ke liye follow karo.\nHashtags (5 se 8): #digitalmarketing #seo #socialmediamarketing #googleads #marketingtips #learndigitalmarketing #[shehar]")
doc.add_heading("Pinned comment (bina pitch)", level=2)
doc.add_paragraph("Source: [official page ka naam]. Aap kaunsa topic agle reel mein dekhna chahte ho? Neeche likho.")
doc.add_heading("Kya nahi karna", level=1)
bullets(["Course, fees, batch, demo class, admission ka zikr.", "WhatsApp ya phone number (bio mein jo hai wahi kaafi hai).", "'HSIM mein aao' ya 'humare course mein' jaisi line.", "Student ke result ya placement ke daave.", "Doosre ka content bina permission."])
doc.save("HSIM_Pure_Information_Content.docx"); 
tot = []
for title, hook, teach, take, *_ in S:
    n = len((hook + " " + teach + " " + take).split()); tot.append(n)
print("saved", len(S), "reels; words:", tot)
