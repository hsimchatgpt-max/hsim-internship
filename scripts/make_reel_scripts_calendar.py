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

t = doc.add_paragraph(); r = t.add_run("HSIM: 14 Reel scripts (25-30 sec), 30 din ke calendar ke hisaab se"); r.bold = True; r.font.size = Pt(19); r.font.color.rgb = BLUE
p = doc.add_paragraph(); r = p.add_run("3 Dec 2026 se 1 Jan 2027. Instagram aur Facebook Reels. Audience: students aur college students."); r.italic = True; r.font.color.rgb = RGBColor(0x55,0x55,0x55)

doc.add_heading("Pehle ye padhein", level=1)
for s in (
 "Har script ~70 se 85 shabd ki hai, jo bolne par 25 se 30 second hoti hai. Format: Hook (3 sec), Samjhao (20 sec), Takeaway (5 sec).",
 "Jahan [square bracket] hai wahan aapko asli detail bharni hai (student ka naam, project, time). Wo scripts: 12 Dec, 19 Dec, 27 Dec, 31 Dec.",
 "Student ka kaam, kahani ya photo daalne se pehle student ki permission zaroor lein.",
 "Template scripts (12, 19, 27, 31 Dec) mein [bracket] bharne ke baad jo shabd badhenge, usse script thodi lambi ho sakti hai. Zarurat ho to ek line kam kar dein.",
 "Rupaye ke numbers sirf example hain. Koi guarantee (job, salary, placement, fees) tabhi bolein jab proof ho.",
 "Google Ads, Search Console jaise tools ke screens badalte rehte hain. Screen recording karte waqt jo abhi dikhe wahi dikhayein.",
 "Hook pehle frame se shuru ho, koi intro nahi. Hindi subtitle lagayein. Har 3 se 5 second mein cut ya naya card.",
): doc.add_paragraph(s, style="List Bullet")

S = [
 ("3 Dec (Guruvar)", "Digital marketing ke 4 hisse",
  "Aap roz Instagram chalate ho. Iske peeche 4 cheezein kaam karti hain.",
  "Ek, SEO: Google par search karne par aapki website ko upar laana. Do, paid ads: paise dekar Google ya Instagram par ad dikhana. Teen, social media marketing: Instagram aur Facebook par page chalakar audience banana. Chaar, content marketing: kaam ke videos aur posts se bharosa jeetna.",
  "Business ko inka mix chahiye, aur aapko ye sab skills aani chahiye. Save kar lo.",
  "Har point par ek naya card (SEO, Paid ads, Social media, Content). Aakhir mein chaaron icon ek saath.",
  "Aap abhi kaunse year mein ho? Comment karo."),
 ("5 Dec (Shanivar)", "SEO ke 3 hisse",
  "Aapka blog ya project Google par kyun nahi dikhta? Pehle SEO ke 3 hisse samjho.",
  "On-page: website ke andar ka kaam, jaise title, heading aur content. Off-page: doosri websites se aapki website par link, jise backlink kehte hain, jo Google ko bharosa dikhata hai. Technical: website tez chale, mobile par theek dikhe, aur Google use padh sake.",
  "Teeno chahiye. Ek bhi kamzor ho to Google par upar aana mushkil hota hai. Save kar lo.",
  "On-page / Off-page / Technical, teen column. Ek real website ka example.",
  "Aapne kabhi blog ya website banayi hai? Comment karo."),
 ("8 Dec (Mangalvar)", "Google Ads kaise kaam karta hai",
  "Google Ads mein jo sabse zyada paisa de, wahi jeetta hai? Galat.",
  "Aap tab paise dete ho jab koi ad par click kare, ise pay per click kehte hain. Ad kahan dikhega ye bid ke saath quality se bhi tay hota hai: ad kitna relevant hai, aur click ke baad ka page kaisa hai. Jo ad search karne wale ke kaam ka lagta hai, wahi achha chalta hai.",
  "Isliye chhota budget aur achha ad bhi kaam kar sakta hai. Save kar lo.",
  "'BID + QUALITY' ka card. Google Ads ka asli screen (agar ho).",
  "Kya aapne kabhi kisi ad par click kiya hai? Comment karo."),
 ("10 Dec (Guruvar)", "CTR, CPC, CPA ek example se",
  "Dost ki dukaan ke ad par Rs 1,000 lagaye. Result achha tha ya bura?",
  "Example: ad 10,000 logon ko dikha aur 100 ne click kiya. Click rate, yaani CTR, 1 percent. Rs 1,000 mein 100 click, to ek click Rs 10 ka, yaani CPC. 5 logon ne enquiry ki, to ek enquiry Rs 200 ki padi, yaani CPA.",
  "Ye teen numbers batate hain ki ad ka paisa kahan ja raha hai. Ye sirf example hai, aapke numbers alag honge. Save kar lo.",
  "Har number par formula: CTR = clicks / impressions, CPC = kharcha / clicks, CPA = kharcha / enquiry.",
  "Kaunsa number samajh nahi aaya? Comment karo."),
 ("12 Dec (Shanivar)", "HSIM students ne ye banaya (asli kaam dikhayein)",
  "Ye 3 cheezein HSIM ke students ne classroom mein banayi.",
  "Pehli: [student ka project 1], jo [kya kaam karta hai]. Doosri: [project 2], jo [kya kaam karta hai]. Teesri: [project 3], jo [kya kaam karta hai]. Ye sab unhone [kis tool ya kitne time mein] banaya, aur har project mein [ek cheez jo seekhi] seekhi.",
  "Digital marketing sirf theory nahi, practical kaam hai. Jo aap khud banate ho, wahi aapka portfolio banta hai. Aap kaunsa project banana chahte ho?",
  "Har project ki asli screen recording ya photo. Student ki permission se.",
  "Aap kaunsa project banana chahte ho? Comment karo."),
 ("14 Dec (Somvar)", "Marketing funnel",
  "Aap phone ya course seedha nahi khareedte, pehle reviews dekhte ho. Marketing isi par chalti hai.",
  "Customer 3 stage se guzarta hai. Awareness: use pata chalta hai, reel ya video se. Consideration: wo reviews dekhta hai aur 2-3 options compare karta hai. Conversion: demo class ya offer dekhkar faisla leta hai. Isliye sirf 'abhi khareedo' wali post kaam nahi karti.",
  "Har stage ke liye alag content banao. Save kar lo.",
  "Neeche ki taraf patla hota funnel, teen stage par teen card.",
  "Aap kuch khareedne se pehle kya dekhte ho? Comment karo."),
 ("17 Dec (Budhvar)", "Local SEO: Google Maps par upar kaise aayein",
  "Aap 'coaching near me' search karte ho to pehla wala upar kaise aata hai?",
  "Google Maps par upar aane ke 3 factor hain, jo Google khud batata hai. Relevance: aapki category aur description search se kitni milti hai. Distance: search karne wale se aap kitne paas ho. Prominence: reviews, website aur mentions se aap kitne jaane-maane ho.",
  "Sabse aasaan kadam: Business Profile poori bharo, photos daalo aur reviews badhao. Save kar lo.",
  "Google Maps ka screen recording, teen factor par teen text card.",
  "Aapke area ki kaunsi dukaan Maps par upar dikhti hai? Comment karo."),
 ("19 Dec (Shanivar)", "Student ki kahani (student khud bole)",
  "12th ke baad maine digital marketing kyun chuna?",
  "Mera naam [naam] hai. 12th ke baad main [pehle kya soch raha tha]. Mujhe laga [mann mein kya sawal tha]. Phir maine [demo class ya course] dekha aur [kya seekha]. Aaj main [asli kaam, jaise project bana raha hoon].",
  "Agar aap bhi soch mein ho, to pehle demo class dekho, phir faisla lo. Koi jaldi nahi hai.",
  "Student seedha camera mein, simple background. Kahani sirf asli ho, koi bhi result jo sach nahi wo na bolein.",
  "Aap 12th ke baad kya soch rahe ho? Comment karo."),
 ("21 Dec (Somvar)", "Google Search Console kya hai",
  "Apna blog ya portfolio banaya hai? Ye free tool batata hai log kaise aate hain.",
  "Ye Google ka official free tool hai. Isme dikhta hai kaunse keyword se visit aaya, website kitni baar dikhi, kitne click mile, aur average position kya hai. Aapko bas apni website ko verify karna hota hai. Isse pata chalta hai ki log kis sawal ke saath aapki website par aa rahe hain.",
  "Portfolio banane wale har student ko ye use karna chahiye. Save kar lo.",
  "Search Console ka asli screen (apni website ka), har number par highlight.",
  "Kya aapke paas apna portfolio ya blog hai? Comment karo."),
 ("23 Dec (Budhvar)", "Pehla freelancing client kaise milega",
  "Pehla freelancing client door mat dhoondho. Wo aapke aas-paas hi hai.",
  "Ek, apni jaan-pehchaan ki dukaan ya business dekho. Do, unka Instagram page dekhkar 3 sudhar likho, jaise bio, posts aur link. Teen, ek chhota kaam free mein karke dikhao, taaki wo aapka kaam dekh sakein. Phir pooch sakte ho ki kya wo ise regular karwana chahenge.",
  "Kaam dikhega to baat aage badhegi, aur pehle client se hi aap sabse zyada seekhoge. Ye dost ko bhejo jo freelancing shuru karna chahta hai.",
  "Teen step par teen card. Ek Instagram page ka example.",
  "Kya aap freelancing shuru karna chahte ho? Comment karo."),
 ("27 Dec (Shanivar)", "Classroom ka ek din (asli clip)",
  "HSIM ke classroom mein ek din kaisa hota hai?",
  "Subah [time] class shuru hoti hai. Pehle [aaj ka topic] samjhaya jaata hai. Phir live account par practical karte hain: [kya kiya]. Beech mein [doubt session ya group task] hota hai. Aakhir mein [ghar ke liye task] milta hai, jise agle din check kiya jaata hai.",
  "Theory kam, practical zyada. Aap kaunsa topic classroom mein dekhna chahte ho?",
  "Asli classroom ya lab ka clip, trainer ka session, student laptop par kaam karte hue.",
  "Aap kaunsa topic classroom mein dekhna chahte ho? Comment karo."),
 ("29 Dec (Somvar)", "Instagram bio ko behtar kaise banayein",
  "Aapka Instagram bio kya batata hai? 4 cheezein theek karo.",
  "Ek, name mein wo keyword daalo jisse log aapko dhoondhein, jaise 'Riya | Digital Marketer'. Do, bio mein 1 line mein batao aap kya karte ho aur kiske liye. Teen, link ek hi rakho, kaam ka. Chaar, highlights mein apna sabse achha kaam dikhao.",
  "Ye sirf 5 minute ka kaam hai, aur isse profile par aane wale ko pehle hi second mein samajh aa jaata hai aap kya karte ho. Save kar lo.",
  "Ek Instagram profile ka before aur after, har point par highlight.",
  "Aapka bio kya hai? Comment karo."),
 ("31 Dec (Budhvar)", "2026 recap aur thank you",
  "2026 mein humne kya seekha? 3 baatein.",
  "Ek: [sabse zaroori topic ya badlav, jaise AI ka use]. Do: [students ka kaam ya koi event, jaise seminar]. Teen: [aapka sabse bada lesson]. Jo sabse zyada kaam aaya: [kaunsa topic]. Jo 2027 mein badhana hai: [kaunsa topic]. Is saal [asli number ya hasil, sirf jo sach ho]. Aap sabne [kya sath diya].",
  "Aap sabka shukriya. 2027 mein aap kya seekhna chahte ho? Comment karo.",
  "Is saal ki asli photos aur clips, trainer ya founder camera mein.",
  "2027 mein aap kya seekhna chahte ho? Comment karo."),
 ("1 Jan 2027 (Shukravar)", "Naye saal ke 3 skill goals",
  "Naya saal, nayi skill. Ye 3 goals banao.",
  "Ek, ek skill chuno: SEO, ads, social media ya AI. Do, roz 30 minute do, kam se kam ek mahine. Teen, mahine mein ek chhota project banao, jaise ek page ka content plan ya ek blog, aur use portfolio mein daalo.",
  "Chhote kadam, lagataar chalne se hi skill banti hai. Ek dost ko tag karo jo ye aapke saath karega. Aapka pehla goal kya hai? Save kar lo.",
  "Teen goal par teen card, aakhir mein HSIM logo.",
  "Aapka pehla goal kya hai? Comment karo."),
]
for i, (date, title, hook, teach, take, screen, ask) in enumerate(S, 1):
    doc.add_heading(f"Script {i}: {title}", level=2)
    pp = doc.add_paragraph(); rr = pp.add_run(f"Post ki date: {date}"); rr.italic = True; rr.font.size = Pt(9.5)
    tbl = doc.add_table(rows=5, cols=2); tbl.style = "Table Grid"; tbl.autofit = False
    tbl.columns[0].width = Cm(3.8); tbl.columns[1].width = Cm(13.2)
    rows = (("Hook (0-3 sec)", hook), ("Samjhao (3-23 sec)", teach), ("Takeaway (23-28 sec)", take), ("Screen par", screen), ("Comment ka sawal", ask))
    for ri, (a, b) in enumerate(rows):
        c0, c1 = tbl.rows[ri].cells; c0.width = Cm(3.8); c1.width = Cm(13.2)
        c0.text = ""; r0 = c0.paragraphs[0].add_run(a); r0.bold = True; r0.font.color.rgb = BLUE; shade(c0, "EEF3FB"); c1.text = b
    doc.add_paragraph().paragraph_format.space_after = Pt(2)

doc.add_heading("Shoot plan: 14 reels 2 dino mein", level=1)
for s in (
 "Din 1 (talking head, 7 reels): Scripts 1, 2, 3, 4, 6, 12, 14. Ek hi jagah, ek hi kapde mein. Har script 2-3 take.",
 "Din 1 ke baad: Scripts 7 aur 9 ke liye screen recording (Google Maps, Search Console) alag se.",
 "Din 2 (asli clips, 5 reels): Script 5 (students ke project), Script 8 (student ki kahani), Script 10 (freelancing, teen card), Script 11 (classroom), Script 13 (recap, saal ki photos).",
 "Edit: subtitle Hindi mein, har 3-5 sec mein cut, pehle frame par hook ka text, aakhir mein HSIM logo chhota kone mein.",
 "Posting: calendar ki date par, shaam 7 se 9 ke beech Instagram par, aur wahi Reel Facebook par bhi. Pehle 1 ghante mein comments ka jawab dein.",
): doc.add_paragraph(s, style="List Bullet")
doc.save("HSIM_14_Reel_Scripts_Calendar.docx"); print("saved", len(S))
