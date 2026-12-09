"""
Seed data for the St. Joseph's College (Cuddalore) chatbot.

Run once to fill MongoDB:   python seed_data.py
(app.py also seeds automatically if the database is empty.)

DATA QUALITY - PLEASE READ
  * Facts taken from the college's own 2025-26 prospectus / NAAC report:
    address, phone, email, shifts (15 UG boys / 14 UG girls / 14 PG / 8 PhD),
    admission process, scholarships, hostel, cafe, placements, clubs.
  * FEES: only rough figures from third-party listing sites, or plain SAMPLE
    values. Every course has "verified": False, so the bot adds
    "approximate - confirm with the college office". Replace with the
    official fee list, then set verified to True.
  * TIMINGS, STRENGTH (boys/girls split), BLOCK LIST and MAP COORDINATES are
    approximate / sample values (verified False). Correct them in MongoDB.
  * STUDENTS and RESULTS below are FAKE DEMO DATA, flagged demo=True.
    Load real data with import_data.py. The bot only ever shows what is in
    the database; it never makes up marks.
"""
from werkzeug.security import generate_password_hash

# --------------------------------------------------------------------------
# College
# --------------------------------------------------------------------------
COLLEGE = {
    "name_en": "St. Joseph's College of Arts & Science (Autonomous), Cuddalore",
    "name_ta": "செயின்ட் ஜோசப்ஸ் கலை மற்றும் அறிவியல் கல்லூரி (தன்னாட்சி), கடலூர்",
    "address_en": "St. Joseph's College Road, Manjakuppam, Cuddalore - 607 001, Tamil Nadu",
    "address_ta": "செயின்ட் ஜோசப்ஸ் கல்லூரி சாலை, மஞ்சக்குப்பம், கடலூர் - 607 001, தமிழ்நாடு",
    "phone": "94438 10062 / 63853 17801",
    "email": "josecol27998@gmail.com",
    "website": "https://sjctnc.edu.in",
    "admission_url": "http://admission.sjctnc.edu.in",
    "established": 1991,
    "campus_acres": 40,
    "affiliation": "Annamalai University",
    "naac": "A Grade (3rd cycle)",
    "nirf": "Band 201-300 (2024)",
    "programmes": {"ug_boys": 15, "ug_girls": 14, "pg": 14, "phd": 8, "total": 51},
    "strength": {            # approximate: NAAC SSR / listing sites. EDIT ME.
        "total": 5600, "boys": 3100, "girls": 2500,
        "source_en": "approximate figures",
        "source_ta": "தோராயமான எண்ணிக்கை",
        "verified": False,
    },
    "timing": {              # SAMPLE values. EDIT ME.
        "days_en": "Monday to Friday", "days_ta": "திங்கள் முதல் வெள்ளி வரை",
        "shifts": [
            {"name_en": "Shift I - UG Boys & all PG", "name_ta": "முதல் பிரிவு - இளநிலை மாணவர்கள் & முதுநிலை",
             "time": "8:30 AM - 1:30 PM"},
            {"name_en": "Shift II - UG Girls", "name_ta": "இரண்டாம் பிரிவு - இளநிலை மாணவிகள்",
             "time": "1:30 PM - 5:00 PM"},
        ],
        "office_en": "Administrative office: 9:30 AM - 4:30 PM",
        "office_ta": "அலுவலகம்: காலை 9:30 - மாலை 4:30",
        "verified": False,
    },
    "hostel_en": ("Boys: hostel inside the campus with spacious rooms and indoor/outdoor games.\n"
                  "Girls: a separate hostel within walking distance, run by the Sisters of Don Guanella."),
    "hostel_ta": ("மாணவர்கள்: வளாகத்திற்குள் விசாலமான அறைகளுடன் விடுதி உள்ளது.\n"
                  "மாணவிகள்: நடந்து செல்லும் தூரத்தில் தனி விடுதி (டான் குவானெல்லா சகோதரிகள் நடத்துகின்றனர்)."),
    "canteen_en": "St. Joseph's Cafe is on the campus, next to Maithri Bhavan (Guest House). It serves snacks and meals. Photocopy facility is also available on campus.",
    "canteen_ta": "செயின்ட் ஜோசப்ஸ் கஃபே வளாகத்திற்குள், மைத்ரி பவன் (விருந்தினர் இல்லம்) அருகில் உள்ளது. சிற்றுண்டி மற்றும் உணவு கிடைக்கும். நகல் எடுக்கும் வசதியும் உள்ளது.",
    "placement_en": "The Career Guidance & Placement Cell arranges on-campus / off-campus drives, pre-placement training and mock interviews. Recruiters include TCS, Infosys, Wipro, HCL, Zoho, Cognizant and Accenture. 1000+ placements so far.",
    "placement_ta": "தொழில் வழிகாட்டல் & வேலைவாய்ப்பு மையம் வளாக / வெளி நேர்காணல்கள், பயிற்சி மற்றும் மாதிரி நேர்காணல்களை நடத்துகிறது. TCS, Infosys, Wipro, HCL, Zoho, Cognizant, Accenture போன்ற நிறுவனங்கள் வருகின்றன. இதுவரை 1000+ வேலைவாய்ப்புகள்.",
    "admission_en": ("Admission is based on HSC marks (entrance test + interview where applicable). Three modes: online "
                     "(http://admission.sjctnc.edu.in), in-person at the Administrative Block, or mixed.\n"
                     "Documents (UG): TC, conduct & community certificates, HSC (+1 & +2) mark sheets, Aadhaar, 2 photos "
                     "(Roman Catholic candidates: parish priest's letter).\n"
                     "The college does NOT accept any donation. Helpline: 94438 10062 / 63853 17801"),
    "admission_ta": ("சேர்க்கை HSC மதிப்பெண் அடிப்படையில் நடைபெறும். ஆன்லைன் (http://admission.sjctnc.edu.in), நேரடி (நிர்வாகத் தொகுதி) அல்லது கலப்பு முறை.\n"
                     "UG ஆவணங்கள்: TC, நடத்தை & சாதிச் சான்றிதழ், +1 & +2 மதிப்பெண் பட்டியல், ஆதார், 2 புகைப்படங்கள்.\n"
                     "கல்லூரி எந்த நன்கொடையும் பெறுவதில்லை. உதவி எண்: 94438 10062 / 63853 17801"),
    "about_en": ("St. Joseph's College of Arts & Science (Autonomous) is a Christian minority institution in Cuddalore run by the "
                 "Archdiocese of Pondicherry-Cuddalore. Its roots go back to 1884; it was reborn in 1991, became autonomous in 2008, "
                 "and is re-accredited by NAAC with 'A' grade. Campus: about 40 acres, Wi-Fi enabled, with a computerised library "
                 "of 30,000+ books. UG is shift-wise: Shift I for boys, Shift II for girls; PG is co-educational."),
    "about_ta": ("செயின்ட் ஜோசப்ஸ் கலை மற்றும் அறிவியல் கல்லூரி (தன்னாட்சி) புதுச்சேரி-கடலூர் உயர்மறைமாவட்டத்தால் நடத்தப்படும் சிறுபான்மை கல்லூரி. "
                 "1884-ல் தொடங்கிய வரலாறு, 1991-ல் மீண்டும் தொடக்கம், 2008-ல் தன்னாட்சி, NAAC 'A' தரம். சுமார் 40 ஏக்கர் வளாகம், Wi-Fi வசதி, "
                 "30,000+ நூல்கள் கொண்ட கணினி மயமான நூலகம். UG: முதல் பிரிவு மாணவர்களுக்கு, இரண்டாம் பிரிவு மாணவிகளுக்கு; PG இருபாலருக்கும்."),
}

# --------------------------------------------------------------------------
# Courses  (subject = key used by the bot to understand "cs", "ai", "bba" ...)
# --------------------------------------------------------------------------
ALIASES = {
    "cs": ["cs", "cse", "computer science", "comp science", "கணினி அறிவியல்"],
    "ai": ["ai", "artificial intelligence", "செயற்கை நுண்ணறிவு"],
    "ca": ["bca", "computer application", "computer applications", "கணினி பயன்பாடு"],
    "it": ["information technology", "msc it", "mscit"],
    "bba": ["bba", "business administration"],
    "mba": ["mba", "twinning"],
    "commerce": ["bcom", "mcom", "b com", "m com", "commerce", "வணிகவியல்"],
    "bank": ["bank management", "bcom bank management", "bcom bm"],
    "maths": ["maths", "math", "mathematics", "கணிதம்"],
    "physics_ca": ["physics with computer applications", "physics with ca"],
    "physics": ["physics", "இயற்பியல்"],
    "chemistry": ["chemistry", "வேதியியல்"],
    "microbiology": ["microbiology", "micro biology", "microbio", "applied microbiology", "நுண்ணுயிரியல்"],
    "biochemistry": ["biochemistry", "bio chemistry", "biochem", "உயிர் வேதியியல்"],
    "zoology": ["zoology", "விலங்கியல்"],
    "history": ["history", "வரலாறு"],
    "english": ["english", "ஆங்கிலம்"],
    "tamil": ["tamil", "தமிழ்"],
    "msw": ["msw", "social work", "சமூகப் பணி"],
}

HSC_MATHS = "HSC with Mathematics / Business Maths / Statistics / Computer Science / Computer Applications"


def _c(code, subject, level, en, ta, fee, shift, elig, src="sample"):
    return {"code": code, "subject": subject, "level": level, "name_en": en, "name_ta": ta,
            "fee": fee, "fee_source": src, "verified": False, "shift": shift,
            "eligibility": elig, "aliases": ALIASES[subject]}


COURSES = [
    # ---- UG (fees are rough / sample - see note at top) ----
    _c("bsc_cs", "cs", "UG", "B.Sc. Computer Science", "B.Sc. கணினி அறிவியல்", 32000, "Boys & Girls", HSC_MATHS, "listing"),
    _c("bsc_ai", "ai", "UG", "B.Sc. Artificial Intelligence", "B.Sc. செயற்கை நுண்ணறிவு", 32000, "Boys & Girls", HSC_MATHS),
    _c("bca", "ca", "UG", "B.C.A.", "B.C.A.", 32000, "Boys & Girls", HSC_MATHS),
    _c("bba", "bba", "UG", "B.B.A.", "B.B.A.", 15000, "Boys & Girls", "HSC with Commerce / Accountancy"),
    _c("bcom", "commerce", "UG", "B.Com. (General)", "B.Com. (பொது)", 12000, "Boys & Girls", "HSC with Commerce & Accountancy", "listing"),
    _c("bcom_bm", "bank", "UG", "B.Com. (Bank Management)", "B.Com. (வங்கி மேலாண்மை)", 14000, "Boys & Girls", "HSC with Commerce & Accountancy"),
    _c("bsc_maths", "maths", "UG", "B.Sc. Mathematics", "B.Sc. கணிதம்", 11100, "Boys & Girls", "HSC with Mathematics, Physics, Chemistry", "listing"),
    _c("bsc_physics", "physics", "UG", "B.Sc. Physics", "B.Sc. இயற்பியல்", 12000, "Boys & Girls", "HSC with Mathematics, Physics, Chemistry"),
    _c("bsc_physics_ca", "physics_ca", "UG", "B.Sc. Physics with Computer Applications", "B.Sc. இயற்பியல் (கணினி பயன்பாட்டுடன்)", 14000, "Boys only", "HSC with Mathematics, Physics, Chemistry / Computer Science"),
    _c("bsc_chemistry", "chemistry", "UG", "B.Sc. Chemistry", "B.Sc. வேதியியல்", 12700, "Boys & Girls", "HSC with Chemistry and Mathematics / Biology", "listing"),
    _c("bsc_micro", "microbiology", "UG", "B.Sc. Microbiology", "B.Sc. நுண்ணுயிரியல்", 20000, "Boys & Girls", "HSC with Biology / Botany & Zoology"),
    _c("bsc_biochem", "biochemistry", "UG", "B.Sc. Biochemistry", "B.Sc. உயிர் வேதியியல்", 20000, "Boys & Girls", "HSC with Biochemistry / Biology / Chemistry"),
    _c("bsc_zoology", "zoology", "UG", "B.Sc. Zoology", "B.Sc. விலங்கியல்", 20000, "Boys & Girls", "HSC with Botany, Zoology, Biology, Chemistry"),
    _c("ba_english", "english", "UG", "B.A. English", "B.A. ஆங்கிலம்", 14000, "Boys & Girls", "HSC with English"),
    _c("ba_history", "history", "UG", "B.A. History", "B.A. வரலாறு", 14000, "Boys only", "HSC pass"),
    _c("ba_tamil", "tamil", "UG", "B.A. Tamil", "B.A. தமிழ்", 14000, "Girls only", "HSC with Tamil"),
    # ---- PG ----
    _c("msc_cs", "cs", "PG", "M.Sc. Computer Science", "M.Sc. கணினி அறிவியல்", 26000, "Co-ed", "B.Sc. Computer Science / B.C.A.", "listing"),
    _c("msc_it", "it", "PG", "M.Sc. Information Technology", "M.Sc. தகவல் தொழில்நுட்பம்", 26000, "Co-ed", "B.C.A. / B.Sc. with Mathematics or Statistics", "listing"),
    _c("msc_maths", "maths", "PG", "M.Sc. Mathematics", "M.Sc. கணிதம்", 26000, "Co-ed", "B.Sc. Mathematics", "listing"),
    _c("msc_physics", "physics", "PG", "M.Sc. Physics", "M.Sc. இயற்பியல்", 26000, "Co-ed", "B.Sc. Physics", "listing"),
    _c("msc_chemistry", "chemistry", "PG", "M.Sc. Chemistry", "M.Sc. வேதியியல்", 26000, "Co-ed", "B.Sc. Chemistry / Industrial Chemistry", "listing"),
    _c("msc_biochem", "biochemistry", "PG", "M.Sc. Biochemistry", "M.Sc. உயிர் வேதியியல்", 26000, "Co-ed", "B.Sc. with 55% (Biochemistry / Chemistry / Biology)", "listing"),
    _c("msc_micro", "microbiology", "PG", "M.Sc. Applied Microbiology", "M.Sc. பயன்பாட்டு நுண்ணுயிரியல்", 26000, "Co-ed", "B.Sc. Microbiology or related life-science degree", "listing"),
    _c("msc_zoology", "zoology", "PG", "M.Sc. Zoology", "M.Sc. விலங்கியல்", 26000, "Co-ed", "B.Sc. with 55% in Zoology / Biology", "listing"),
    _c("mcom", "commerce", "PG", "M.Com.", "M.Com.", 20000, "Co-ed", "B.Com. / B.B.A. / related degree", "listing"),
    _c("ma_english", "english", "PG", "M.A. English", "M.A. ஆங்கிலம்", 14000, "Co-ed", "B.A. English / any degree with 55% and Part II English"),
    _c("ma_history", "history", "PG", "M.A. History", "M.A. வரலாறு", 14000, "Co-ed", "B.A. History (preferred) / any degree"),
    _c("ma_tamil", "tamil", "PG", "M.A. Tamil", "M.A. தமிழ்", 14000, "Co-ed", "B.A. Tamil / any degree with Part I Tamil and 55%"),
    _c("msw", "msw", "PG", "M.S.W. (Social Work)", "M.S.W. (சமூகப் பணி)", 14000, "Co-ed", "Any degree", "listing"),
    _c("mba", "mba", "PG", "MBA (Twinning with Pondicherry University, Sundays only)", "MBA (புதுச்சேரி பல்கலைக்கழக இணைப்பு, ஞாயிறு மட்டும்)", None, "Co-ed", "Any degree from a UGC-recognised university; no age limit"),
]

# --------------------------------------------------------------------------
# Government schemes / scholarships
# --------------------------------------------------------------------------
SCHEMES = [
    {"name_en": "Post-Matric Scholarship (SC / ST)", "name_ta": "பிந்தைய மெட்ரிக் உதவித்தொகை (SC / ST)",
     "desc_en": "Central / State scholarship for SC/ST students. The college facilitates applications (prospectus).",
     "desc_ta": "SC/ST மாணவர்களுக்கான மத்திய / மாநில உதவித்தொகை. விண்ணப்பிக்க கல்லூரி உதவும்."},
    {"name_en": "Minority Scholarships (Central / State)", "name_ta": "சிறுபான்மையினர் உதவித்தொகை (மத்திய / மாநில)",
     "desc_en": "For students of notified minority communities, applied through the National Scholarship Portal / State portal.",
     "desc_ta": "அறிவிக்கப்பட்ட சிறுபான்மை மாணவர்களுக்கு; தேசிய உதவித்தொகை இணையதளம் / மாநில இணையதளம் வழியாக விண்ணப்பிக்கலாம்."},
    {"name_en": "BC / MBC / DNC Scholarship (Tamil Nadu Govt.)", "name_ta": "BC / MBC / DNC உதவித்தொகை (தமிழ்நாடு அரசு)",
     "desc_en": "State scholarship for eligible backward-class students.",
     "desc_ta": "தகுதியுள்ள பிற்படுத்தப்பட்ட வகுப்பு மாணவர்களுக்கான மாநில உதவித்தொகை."},
    {"name_en": "First Graduate Scholarship (Tamil Nadu Govt.)", "name_ta": "முதல் தலைமுறை பட்டதாரி உதவித்தொகை (தமிழ்நாடு அரசு)",
     "desc_en": "Support for students who are the first graduate in their family.",
     "desc_ta": "குடும்பத்தில் முதல் பட்டதாரியாகும் மாணவர்களுக்கான உதவி."},
    {"name_en": "Pudhumai Penn (Moovalur Ramamirtham) - Girls", "name_ta": "புதுமைப் பெண் திட்டம் - மாணவிகள்",
     "desc_en": "Monthly Rs.1,000 for girls from government schools who join UG (Shift II applicants).",
     "desc_ta": "அரசுப் பள்ளியில் படித்து UG சேரும் மாணவிகளுக்கு மாதம் ரூ.1,000."},
    {"name_en": "Tamil Pudhalvan - Boys", "name_ta": "தமிழ் புதல்வன் திட்டம் - மாணவர்கள்",
     "desc_en": "Monthly Rs.1,000 for boys from government schools who join UG (Shift I applicants).",
     "desc_ta": "அரசுப் பள்ளியில் படித்து UG சேரும் மாணவர்களுக்கு மாதம் ரூ.1,000."},
    {"name_en": "Central Sector Scholarship", "name_ta": "மத்திய துறை உதவித்தொகை",
     "desc_en": "For meritorious students (top percentile in Class 12) with family income limits.",
     "desc_ta": "பிளஸ் 2-ல் உயர் மதிப்பெண் பெற்ற, வருமான வரம்புக்குட்பட்ட மாணவர்களுக்கு."},
    {"name_en": "College Fee Concession", "name_ta": "கல்லூரி கட்டண சலுகை",
     "desc_en": "College gives free / half / sports concessions to economically poor and sports students. Forms are at the college office.",
     "desc_ta": "பொருளாதார ரீதியாக பின்தங்கிய மற்றும் விளையாட்டு மாணவர்களுக்கு முழு / பாதி சலுகை. படிவம் கல்லூரி அலுவலகத்தில்."},
]

# --------------------------------------------------------------------------
# Campus map  (coordinates are APPROXIMATE placeholders. Open the map, click
# the exact spot to read lat/lng, then update the document in MongoDB.)
# --------------------------------------------------------------------------
_BASE_LAT, _BASE_LNG = 11.7480, 79.7650


def _loc(id_, type_, block, en, ta, d_en, d_ta, kws, dy, dx):
    return {"id": id_, "type": type_, "is_block": block, "name_en": en, "name_ta": ta,
            "desc_en": d_en, "desc_ta": d_ta, "keywords": kws,
            "lat": round(_BASE_LAT + dy, 6), "lng": round(_BASE_LNG + dx, 6)}


LOCATIONS = [
    _loc("gate", "gate", False, "Main Gate", "பிரதான வாயில்", "Entrance from St. Joseph's College Road.", "செயின்ட் ஜோசப்ஸ் கல்லூரி சாலை நுழைவாயில்.", ["gate", "main gate", "entrance", "நுழைவாயில்", "வாயில்"], -0.0016, 0.0000),
    _loc("admin", "admin", True, "Administrative Block", "நிர்வாகத் தொகுதி", "Principal's office, admission and fee counters.", "முதல்வர் அலுவலகம், சேர்க்கை மற்றும் கட்டணப் பிரிவு.", ["admin", "administrative", "office", "principal", "அலுவலகம்", "நிர்வாகம்"], -0.0007, 0.0001),
    _loc("library", "library", True, "Library", "நூலகம்", "Computerised open-access library with 30,000+ books.", "30,000+ நூல்கள் கொண்ட கணினி மயமான திறந்த நூலகம்.", ["library", "நூலகம்"], 0.0001, -0.0008),
    _loc("cs", "academic", True, "Computer Science & AI Block", "கணினி அறிவியல் & AI தொகுதி", "CS, AI, BCA, IT departments and computer labs.", "CS, AI, BCA, IT துறைகள் மற்றும் கணினி ஆய்வகங்கள்.", ["cs block", "computer science block", "computer lab", "computer block", "ai block"], 0.0009, -0.0003),
    _loc("physics", "academic", True, "Physics Block", "இயற்பியல் தொகுதி", "Physics department and laboratories.", "இயற்பியல் துறை மற்றும் ஆய்வகங்கள்.", ["physics block"], 0.0011, 0.0009),
    _loc("chemistry", "academic", True, "Chemistry Block", "வேதியியல் தொகுதி", "Chemistry department with IR / UV / HPLC / GC instruments.", "IR / UV / HPLC / GC கருவிகளுடன் வேதியியல் துறை.", ["chemistry block"], 0.0004, 0.0014),
    _loc("commerce", "academic", True, "Commerce & Management Block", "வணிகவியல் & மேலாண்மை தொகுதி", "B.Com, B.Com (BM), BBA, M.Com, MBA classes.", "B.Com, B.Com (BM), BBA, M.Com, MBA வகுப்புகள்.", ["commerce block", "bba block", "management block"], -0.0003, 0.0013),
    _loc("arts", "academic", True, "Arts Block", "கலைத் தொகுதி", "English, History, Tamil and Social Work.", "ஆங்கிலம், வரலாறு, தமிழ் மற்றும் சமூகப் பணி.", ["arts block", "english block", "history block", "tamil block"], 0.0006, -0.0014),
    _loc("lifesci", "academic", True, "Life Sciences Block", "உயிர் அறிவியல் தொகுதி", "Microbiology, Biochemistry and Zoology.", "நுண்ணுயிரியல், உயிர் வேதியியல், விலங்கியல்.", ["life science", "life sciences", "microbiology block", "biochemistry block", "zoology block"], -0.0004, -0.0013),
    _loc("alumni", "academic", True, "Alumni Block", "முன்னாள் மாணவர் தொகுதி", "Alumni association and meeting rooms.", "முன்னாள் மாணவர் சங்கம் மற்றும் கூட்ட அறைகள்.", ["alumni"], -0.0010, 0.0012),
    _loc("media", "academic", True, "Media Centre", "ஊடக மையம்", "Media and audio-visual centre.", "ஊடக மற்றும் ஒளி-ஒலி மையம்.", ["media centre", "media center", "media"], 0.0014, -0.0010),
    _loc("auditorium", "hall", True, "Auditorium", "அரங்கம்", "Programmes, graduation day and cultural events.", "நிகழ்ச்சிகள், பட்டமளிப்பு மற்றும் கலை விழாக்கள்.", ["auditorium", "hall", "அரங்கம்"], 0.0003, 0.0004),
    _loc("guesthouse", "other", True, "Maithri Bhavan (Guest House)", "மைத்ரி பவன் (விருந்தினர் இல்லம்)", "Guest house; the college cafe is next to it.", "விருந்தினர் இல்லம்; கல்லூரி கஃபே அருகில் உள்ளது.", ["guest house", "guesthouse", "maithri", "maithri bhavan"], -0.0011, -0.0004),
    _loc("canteen", "canteen", False, "St. Joseph's Cafe (Canteen)", "செயின்ட் ஜோசப்ஸ் கஃபே (கேன்டீன்)", "Snacks and meals, next to Maithri Bhavan.", "சிற்றுண்டி மற்றும் உணவு; மைத்ரி பவன் அருகில்.", ["canteen", "cafe", "café", "mess", "food court", "கேன்டீன்", "கஃபே", "உணவகம்"], -0.0013, -0.0007),
    _loc("hostel", "hostel", False, "Boys Hostel", "மாணவர் விடுதி", "Hostel for boys inside the campus.", "வளாகத்திற்குள் உள்ள மாணவர் விடுதி.", ["hostel", "boys hostel", "hostal", "விடுதி"], 0.0016, 0.0003),
    _loc("ground", "sports", False, "Sports Ground", "விளையாட்டு மைதானம்", "Basketball, football, table-tennis and other games.", "கூடைப்பந்து, கால்பந்து, மேசைப்பந்து மற்றும் பிற விளையாட்டுகள்.", ["ground", "playground", "sports", "மைதானம்"], 0.0019, 0.0013),
]

# --------------------------------------------------------------------------
# DEMO students + results (FAKE - replace using import_data.py)
# --------------------------------------------------------------------------
DEMO_PASSWORD = "demo@123"


def _student(roll, name, dept, year, dob, email, phone):
    return {"roll_no": roll, "name": name, "department": dept, "year": year, "dob": dob,
            "email": email, "phone": phone, "demo": True,
            "password_hash": generate_password_hash(DEMO_PASSWORD)}


def _result(roll, sem, session, ay, subjects):
    total = sum(s[2] for s in subjects)
    mx = sum(s[3] for s in subjects)
    passed = all(s[2] >= 0.4 * s[3] for s in subjects)
    return {"roll_no": roll, "semester": sem, "exam_session": session, "academic_year": ay,
            "subjects": [{"code": c, "name": n, "marks": m, "max": x, "grade": g} for c, n, m, x, g in subjects],
            "total": total, "max_total": mx, "result": "PASS" if passed else "FAIL", "demo": True}


STUDENTS = [
    _student("24CS001", "Arun Kumar (DEMO)", "B.Sc. Computer Science", "II Year", "2006-03-14", "arun.demo@example.com", "9000000001"),
    _student("24CS002", "Priya Dharshini (DEMO)", "B.Sc. Computer Science", "II Year", "2006-08-02", "priya.demo@example.com", "9000000002"),
    _student("24BA001", "Karthik Raj (DEMO)", "B.B.A.", "II Year", "2006-01-21", "karthik.demo@example.com", "9000000003"),
]

RESULTS = [
    _result("24CS001", 1, "Nov/Dec 2024", "2024-25", [
        ("24CS1101", "Programming in C", 78, 100, "B+"), ("24CS1102", "Digital Fundamentals", 66, 100, "B"),
        ("24CS1103", "Discrete Mathematics", 72, 100, "B+"), ("24CS1104", "Tamil / Part I", 81, 100, "A")]),
    _result("24CS001", 2, "Apr/May 2025", "2024-25", [
        ("24CS2101", "Data Structures", 84, 100, "A"), ("24CS2102", "Python Programming", 90, 100, "A+"),
        ("24CS2103", "Computer Organisation", 69, 100, "B"), ("24CS2104", "English / Part II", 75, 100, "B+")]),
    _result("24CS002", 1, "Nov/Dec 2024", "2024-25", [
        ("24CS1101", "Programming in C", 88, 100, "A"), ("24CS1102", "Digital Fundamentals", 79, 100, "B+"),
        ("24CS1103", "Discrete Mathematics", 85, 100, "A"), ("24CS1104", "Tamil / Part I", 92, 100, "A+")]),
    _result("24BA001", 1, "Nov/Dec 2024", "2024-25", [
        ("24BA1101", "Principles of Management", 70, 100, "B+"), ("24BA1102", "Business Accounting", 64, 100, "B"),
        ("24BA1103", "Business Economics", 73, 100, "B+"), ("24BA1104", "English / Part II", 68, 100, "B")]),
]


def seed(db, include_demo=True):
    """Drop and re-create all collections (students/results only if include_demo)."""
    for name in ("college", "courses", "schemes", "locations"):
        db[name].delete_many({})
    db.college.insert_one(dict(COLLEGE))
    db.courses.insert_many([dict(c) for c in COURSES])
    db.schemes.insert_many([dict(s) for s in SCHEMES])
    db.locations.insert_many([dict(l) for l in LOCATIONS])
    if include_demo:
        db.students.delete_many({"demo": True})
        db.results.delete_many({"demo": True})
        db.students.insert_many([dict(s) for s in STUDENTS])
        db.results.insert_many([dict(r) for r in RESULTS])
    db.students.create_index("roll_no", unique=True)
    db.results.create_index([("roll_no", 1), ("semester", 1)], unique=True)
    print("Seeded:", {n: db[n].count_documents({}) for n in ("college", "courses", "schemes", "locations", "students", "results")})


if __name__ == "__main__":
    import config
    from pymongo import MongoClient
    seed(MongoClient(config.MONGO_URI)[config.DB_NAME])
