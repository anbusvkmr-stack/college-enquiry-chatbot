"""
Rule-based bilingual chat engine (English / Tamil / Tanglish).

respond(message, lang, state, repo, ...) -> (reply, new_state)

  reply     = {"text", "buttons": [{"label","send"}], "action": None | {...}, "lang"}
  new_state = small dict kept in the Flask session (used for the result flow:
              roll number -> semester -> marks)

No external AI service is used, so it works with only Flask + MongoDB.
"""
import re

TAMIL = re.compile(r"[஀-௿]")
ROLL_RE = re.compile(r"(?<![A-Za-z0-9])\d{2}[A-Za-z]{2,5}\d{2,4}(?![A-Za-z0-9])")
ROLL_ONLY = re.compile(r"[A-Za-z0-9/\-]{4,15}")


# ----------------------------------------------------------------- helpers
def normalize(text):
    t = text.lower().strip().replace(".", "")          # b.sc -> bsc
    t = re.sub(r"[^\w஀-௿\s]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def has(text, kw):
    """Whole-word match for Latin keywords, substring match for Tamil."""
    if TAMIL.search(kw):
        return kw in text
    return re.search(r"(?<![a-z0-9])" + re.escape(kw) + r"(?![a-z0-9])", text) is not None


def L(lang, en, ta):
    return ta if lang == "ta" else en


def name_of(doc, lang):
    return doc.get("name_ta") if lang == "ta" and doc.get("name_ta") else doc.get("name_en", "")


def inr(n):
    s = str(int(n))
    if len(s) <= 3:
        return "Rs." + s
    last3, rest, parts = s[-3:], s[:-3], []
    while len(rest) > 2:
        parts.insert(0, rest[-2:])
        rest = rest[:-2]
    if rest:
        parts.insert(0, rest)
    return "Rs." + ",".join(parts + [last3])


def R(text, buttons=None, action=None):
    return {"text": text, "buttons": buttons or [], "action": action}


def B(label, send=None):
    return {"label": label, "send": send or label}


# ----------------------------------------------------------------- intents
def _w(weight, *kws):
    return [(k, weight) for k in kws]


# Order matters: on equal score the earlier intent wins.
INTENTS = {
    "result": _w(3, "result", "results", "mark", "marks", "marksheet", "mark sheet", "score", "cgpa", "gpa",
                 "rizalt", "ரிசல்ட்", "மதிப்பெண்", "மதிப்பெண்கள்", "தேர்வு முடிவு"),
    "login": _w(3, "my details", "my profile", "student details", "student detail", "my info", "login", "log in",
                "sign in", "profile", "en vivaram", "என் விவரம்", "என் விவரங்கள்", "மாணவர் விவரம்", "மாணவர் விவரங்கள்"),
    "fees": _w(3, "fee", "fees", "fess", "fee structure", "tuition", "kattanam", "katanam", "கட்டணம்", "கட்டண", "பீஸ்")
            + _w(2, "cost", "how much") + _w(1, "evlo", "evvalavu", "amount", "எவ்வளவு"),
    "timing": _w(3, "timing", "timings", "time table", "hours", "neram", "நேரம்", "நேரங்கள்", "shift", "shifts")
              + _w(2, "enna time", "eppo", "எப்போது", "open", "close", "schedule", "working days"),
    "blocks": _w(3, "block", "blocks", "building", "buildings", "பிளாக்", "கட்டிடம்", "கட்டிடங்கள்", "தொகுதி"),
    "strength": _w(3, "students", "student strength", "strength", "maanavargal", "மாணவர்கள்", "மாணவர்", "மாணவிகள்")
                + _w(2, "boys", "girls", "ladies", "gents") + _w(1, "how many", "count", "evlo per", "population"),
    "schemes": _w(3, "scheme", "schemes", "scholarship", "scholarships", "government", "govt", "pudhumai penn",
                  "tamil pudhalvan", "first graduate", "thittam", "திட்டம்", "திட்டங்கள்", "உதவித்தொகை", "அரசு"),
    "courses": _w(3, "course", "courses", "programme", "programmes", "program", "programs", "department",
                  "departments", "படிப்பு", "படிப்புகள்", "பாடம்", "பாடங்கள்", "துறை", "துறைகள்", "offered"),
    "hostel": _w(3, "hostel", "hostal", "hostels", "தங்கும் விடுதி", "விடுதி"),
    "canteen": _w(3, "canteen", "cafe", "food", "mess", "unavu", "உணவு", "சாப்பாடு", "கேன்டீன்", "கஃபே"),
    "contact": _w(3, "phone", "contact", "email", "mail", "address", "call", "mobile", "முகவரி", "தொடர்பு", "தொலைபேசி"),
    "admission": _w(3, "admission", "admissions", "apply", "application", "join", "joining", "documents",
                    "certificates", "சேர்க்கை", "விண்ணப்பம்", "விண்ணப்பிக்க"),
    "placement": _w(3, "placement", "placements", "job", "jobs", "company", "companies", "recruit", "recruiters",
                    "velai", "வேலை", "வேலைவாய்ப்பு"),
    "about": _w(3, "about", "history", "naac", "established", "autonomous", "college details", "கல்லூரி பற்றி", "வரலாறு")
             + _w(2, "tell me about", "introduce"),
    "map": _w(3, "map", "campus map", "வரைபடம்", "மேப்") + _w(2, "location", "direction", "directions", "route", "வழி"),
    "help": _w(3, "help", "what can you do", "உதவி", "udhavi"),
    "greeting": _w(2, "hi", "hello", "hey", "hai", "vanakkam", "vanakam", "வணக்கம்", "good morning", "good evening", "good afternoon"),
    "thanks": _w(2, "thanks", "thank you", "thankyou", "nandri", "நன்றி"),
}

MAP_WORDS = ["where", "enga", "engae", "engey", "எங்கே", "எங்க", "map", "வரைபடம்", "location", "direction",
             "directions", "route", "pin", "show me", "வழி", "locate"]
CANCEL_WORDS = ["cancel", "stop", "exit", "back", "vendam", "வேண்டாம்", "ரத்து"]
PG_WORDS = ["pg", "postgraduate", "post graduate", "msc", "mcom", "mba", "msw", "master", "masters", "முதுநிலை"]
UG_WORDS = ["ug", "undergraduate", "under graduate", "bsc", "bcom", "bba", "bca", "ba", "இளநிலை"]


def detect_intent(t):
    best, best_score = None, 0
    for name, kws in INTENTS.items():
        s = sum(w for kw, w in kws if has(t, kw))
        if s > best_score:
            best, best_score = name, s
    return best


def detect_level(t):
    if any(has(t, w) for w in PG_WORDS):
        return "PG"
    if any(has(t, w) for w in UG_WORDS):
        return "UG"
    return None


def detect_subjects(t, courses):
    """Return subject keys mentioned in the text, e.g. ['cs','ai']."""
    alias_map = {}
    for c in courses:
        for a in c.get("aliases", []):
            alias_map[a.lower()] = c["subject"]
    found, work = [], t
    for alias in sorted(alias_map, key=len, reverse=True):        # longest alias first
        if has(work, alias):
            subj = alias_map[alias]
            if subj not in found:
                found.append(subj)
            work = work.replace(alias, " ") if TAMIL.search(alias) else re.sub(
                r"(?<![a-z0-9])" + re.escape(alias) + r"(?![a-z0-9])", " ", work)
    return found


def detect_place(t, locations):
    best, best_len = None, 0
    for loc in locations:
        for kw in loc.get("keywords", []):
            if has(t, kw.lower()) and len(kw) > best_len:
                best, best_len = loc, len(kw)
    return best


SEM_WORDS = {"first": 1, "1st": 1, "second": 2, "2nd": 2, "third": 3, "3rd": 3, "fourth": 4, "4th": 4,
             "fifth": 5, "5th": 5, "sixth": 6, "6th": 6, "seventh": 7, "7th": 7, "eighth": 8, "8th": 8}


def parse_semester(t):
    if has(t, "all") or "எல்லா" in t:
        return "all"
    m = re.search(r"(?<!\d)([1-8])(?!\d)", t)
    if m:
        return int(m.group(1))
    for w, n in SEM_WORDS.items():
        if has(t, w):
            return n
    return None


# ----------------------------------------------------------------- handlers
def fee_line(c, lang):
    fee = inr(c["fee"]) + L(lang, " per year", " / ஆண்டு") if c.get("fee") else L(lang, "contact the college office", "கல்லூரி அலுவலகத்தை தொடர்பு கொள்ளவும்")
    return f"• {name_of(c, lang)} ({c['level']}) - {fee}"


def fee_note(docs, college, lang):
    if any(not c.get("verified") for c in docs):
        return "\n\n" + L(lang,
                          f"ℹ️ Fees are approximate. Please confirm the exact fee with the college office: {college.get('phone', '')}",
                          f"ℹ️ கட்டணம் தோராயமானது. சரியான கட்டணத்தை கல்லூரி அலுவலகத்தில் உறுதி செய்யவும்: {college.get('phone', '')}")
    return ""


def h_fees(t, lang, repo):
    courses, college = repo.courses(), repo.college()
    subjects, level = detect_subjects(t, courses), detect_level(t)
    quick = [B("UG fees", "ug fees"), B("PG fees", "pg fees"), B("CS fees", "cs fees"), B("AI fees", "ai fees"), B("BBA fees", "bba fees")]

    if subjects:
        shown, lines, missing = [], [], []
        for s in subjects:
            cand = [c for c in courses if c["subject"] == s]
            pick = [c for c in cand if c["level"] == level] if level else cand
            if pick:
                shown += pick
                lines += [fee_line(c, lang) for c in pick]
            else:
                missing.append((level, cand))
        text = "💰 " + L(lang, "**Fee structure**", "**கட்டண விவரம்**") + "\n" + "\n".join(lines)
        for lv, cand in missing:
            if cand:
                text += "\n" + L(lang, f"({name_of(cand[0], lang)} is not offered at {lv} level.)",
                                 f"({name_of(cand[0], lang)} {lv} நிலையில் இல்லை.)")
        return R(text + fee_note(shown, college, lang), quick)

    if level:
        docs = sorted([c for c in courses if c["level"] == level], key=lambda c: c["name_en"])
        head = "💰 " + L(lang, f"**{level} fee structure (per year)**", f"**{level} கட்டண விவரம் (ஆண்டுக்கு)**")
        return R(head + "\n" + "\n".join(fee_line(c, lang) for c in docs) + fee_note(docs, college, lang),
                 [B("PG fees", "pg fees") if level == "UG" else B("UG fees", "ug fees")])

    return R(L(lang, "Which course fee do you want? Example: **CS fees**, **AI fees**, **BBA fees**, **UG fees** or **PG fees**.",
               "எந்த படிப்பின் கட்டணம் வேண்டும்? உதாரணம்: **CS fees**, **AI fees**, **BBA fees**, **UG fees**, **PG fees**."), quick)


def h_course_info(subjects, level, lang, repo):
    courses, college = repo.courses(), repo.college()
    docs = [c for c in courses if c["subject"] in subjects and (not level or c["level"] == level)]
    if not docs:
        return None
    out = []
    for c in docs:
        fee = inr(c["fee"]) + L(lang, " / year", " / ஆண்டு") if c.get("fee") else L(lang, "contact office", "அலுவலகத்தை அணுகவும்")
        out.append(f"🎓 **{name_of(c, lang)}** ({c['level']})\n"
                   + L(lang, f"Open to: {c['shift']}\nEligibility: {c['eligibility']}\nFee: {fee}",
                       f"சேர்க்கை: {c['shift']}\nதகுதி: {c['eligibility']}\nகட்டணம்: {fee}"))
    return R("\n\n".join(out) + fee_note(docs, college, lang))


def h_timing(lang, repo):
    c = repo.college()
    tm = c.get("timing", {})
    lines = [f"🕘 **{L(lang, 'College timing', 'கல்லூரி நேரம்')}** ({L(lang, tm.get('days_en', ''), tm.get('days_ta', ''))})"]
    for s in tm.get("shifts", []):
        lines.append(f"• {L(lang, s['name_en'], s['name_ta'])}: {s['time']}")
    lines.append("• " + L(lang, tm.get("office_en", ""), tm.get("office_ta", "")))
    if not tm.get("verified"):
        lines.append("\nℹ️ " + L(lang, "Timings may change. Please confirm with the college office.",
                                  "நேரம் மாறலாம். கல்லூரி அலுவலகத்தில் உறுதி செய்யவும்."))
    return R("\n".join(lines))


def h_blocks(lang, repo):
    blocks = [l for l in repo.locations() if l.get("is_block")]
    lines = [f"🏫 " + L(lang, f"The campus has **{len(blocks)} blocks / buildings**:", f"வளாகத்தில் **{len(blocks)} தொகுதிகள் / கட்டிடங்கள்** உள்ளன:")]
    lines += [f"{i}. {name_of(b, lang)}" for i, b in enumerate(blocks, 1)]
    lines.append("\n" + L(lang, "Other places: Main Gate, Cafe, Boys Hostel, Sports Ground.", "மற்றவை: பிரதான வாயில், கஃபே, மாணவர் விடுதி, விளையாட்டு மைதானம்."))
    return R("\n".join(lines), [B("🗺️ " + L(lang, "Open campus map", "வளாக வரைபடம்"), "campus map")])


def h_strength(lang, repo):
    c = repo.college()
    s = c.get("strength", {})
    text = (f"👥 **{L(lang, 'Students in the college', 'கல்லூரி மாணவர் எண்ணிக்கை')}**\n"
            f"• {L(lang, 'Total', 'மொத்தம்')}: {s.get('total', 0):,}\n"
            f"• {L(lang, 'Boys (Shift I)', 'மாணவர்கள் (முதல் பிரிவு)')}: {s.get('boys', 0):,}\n"
            f"• {L(lang, 'Girls (Shift II)', 'மாணவிகள் (இரண்டாம் பிரிவு)')}: {s.get('girls', 0):,}\n"
            f"({L(lang, s.get('source_en', ''), s.get('source_ta', ''))})")
    return R(text)


def h_schemes(lang, repo):
    lines = ["🎓 **" + L(lang, "Government schemes & scholarships", "அரசு திட்டங்கள் & உதவித்தொகைகள்") + "**"]
    for s in repo.schemes():
        lines.append(f"• **{name_of(s, lang)}** - {L(lang, s['desc_en'], s['desc_ta'])}")
    lines.append("\nℹ️ " + L(lang, "Amounts and eligibility change every year. Apply through the college office / official portals.",
                              "தொகை மற்றும் தகுதி ஆண்டுதோறும் மாறலாம். கல்லூரி அலுவலகம் / அரசு இணையதளம் வழியாக விண்ணப்பிக்கவும்."))
    return R("\n".join(lines))


def h_courses(lang, repo):
    c = repo.college()
    p = c.get("programmes", {})
    ug = [x for x in repo.courses() if x["level"] == "UG"]
    pg = [x for x in repo.courses() if x["level"] == "PG"]
    text = ("📚 **" + L(lang, "Programmes offered", "வழங்கப்படும் படிப்புகள்") + f"** ({p.get('total', '')} " + L(lang, "in total", "மொத்தம்") + ")\n"
            + L(lang, f"UG - Boys (Shift I): {p.get('ug_boys')} | UG - Girls (Shift II): {p.get('ug_girls')} | PG: {p.get('pg')} | Ph.D: {p.get('phd')}",
                f"UG மாணவர்கள்: {p.get('ug_boys')} | UG மாணவிகள்: {p.get('ug_girls')} | PG: {p.get('pg')} | Ph.D: {p.get('phd')}")
            + "\n\n**UG:** " + ", ".join(name_of(x, lang) for x in ug)
            + "\n\n**PG:** " + ", ".join(name_of(x, lang) for x in pg)
            + "\n\n" + L(lang, "Ask e.g. \"CS fees\" for details.", "விவரங்களுக்கு \"CS fees\" என்று கேளுங்கள்."))
    return R(text, [B("UG fees", "ug fees"), B("PG fees", "pg fees")])


def h_simple(key, lang, repo, icon, button=None, action=None):
    c = repo.college()
    return R(f"{icon} " + L(lang, c.get(key + "_en", ""), c.get(key + "_ta", "")), button or [], action)


def h_contact(lang, repo):
    c = repo.college()
    text = (f"📞 **{L(lang, 'Contact', 'தொடர்புக்கு')}**\n"
            f"• {L(lang, c.get('address_en', ''), c.get('address_ta', ''))}\n"
            f"• {L(lang, 'Phone', 'தொலைபேசி')}: {c.get('phone', '')}\n"
            f"• Email: {c.get('email', '')}\n• Website: {c.get('website', '')}")
    return R(text, [B("🗺️ " + L(lang, "Map", "வரைபடம்"), "campus map")])


def h_map(t, lang, repo):
    place = detect_place(t, repo.locations())
    if place:
        text = f"📍 **{name_of(place, lang)}**\n{L(lang, place['desc_en'], place['desc_ta'])}\n" + L(lang, "Opening the map...", "வரைபடம் திறக்கிறது...")
        return R(text, action={"type": "open_map", "focus": place["id"]})
    return R("🗺️ " + L(lang, "Here is the campus map. Tap any pin to see the block, canteen or hostel.",
                        "வளாக வரைபடம் இதோ. தொகுதி, கேன்டீன், விடுதி அறிய குறியீட்டை தொடவும்."),
             action={"type": "open_map", "focus": None})


def h_help(lang):
    return R(L(lang,
               "I can help with:\n• 💰 Fees (e.g. \"CS fees\", \"BBA fees\", \"UG fees\")\n• 🕘 College timing\n• 🏫 Blocks & 🗺️ campus map\n"
               "• 👥 Number of students (boys / girls)\n• 🎓 Government schemes\n• 📝 Exam results (type your roll number)\n"
               "• 🔐 Student details (login required)\n• Admission, hostel, canteen, placements, contact\n\nYou can type in English, Tamil or Tanglish.",
               "நான் உதவக்கூடியவை:\n• 💰 கட்டணம் (\"CS fees\", \"BBA fees\", \"UG fees\")\n• 🕘 கல்லூரி நேரம்\n• 🏫 தொகுதிகள் & 🗺️ வரைபடம்\n"
               "• 👥 மாணவர் எண்ணிக்கை\n• 🎓 அரசு திட்டங்கள்\n• 📝 தேர்வு முடிவு (பதிவெண்ணை உள்ளிடவும்)\n"
               "• 🔐 மாணவர் விவரம் (உள்நுழைவு தேவை)\n• சேர்க்கை, விடுதி, கேன்டீன், வேலைவாய்ப்பு, தொடர்பு\n\nதமிழ், ஆங்கிலம் அல்லது Tanglish-ல் கேட்கலாம்."),
             [B("💰 CS fees", "cs fees"), B("🕘 Timing", "college timing"), B("📝 Results", "result"), B("🗺️ Map", "campus map")])


# ----------------------------------------------------------------- results
def h_login(lang, repo, roll):
    if roll:
        s = repo.student(roll)
        if s:
            text = (f"🔐 **{L(lang, 'Your details', 'உங்கள் விவரங்கள்')}**\n"
                    f"• {L(lang, 'Name', 'பெயர்')}: {s['name']}\n• {L(lang, 'Roll No', 'பதிவெண்')}: {s['roll_no']}\n"
                    f"• {L(lang, 'Course', 'படிப்பு')}: {s['department']} ({s['year']})\n"
                    f"• Email: {s.get('email', '-')}\n• {L(lang, 'Phone', 'தொலைபேசி')}: {s.get('phone', '-')}\n"
                    f"• {L(lang, 'Date of birth', 'பிறந்த தேதி')}: {s.get('dob', '-')}")
            return R(text, [B("📝 " + L(lang, "My results", "என் முடிவுகள்"), s["roll_no"])])
    return R(L(lang, "Student details are private. Please log in with your user ID (roll number) and password.",
               "மாணவர் விவரங்கள் தனிப்பட்டவை. உங்கள் பயனர் ஐடி (பதிவெண்) மற்றும் கடவுச்சொல்லுடன் உள்நுழையவும்."),
             action={"type": "open_login"})


def semester_buttons(lang):
    return [B(L(lang, f"Sem {i}", f"பருவம் {i}"), str(i)) for i in range(1, 7)] + [B(L(lang, "All", "அனைத்தும்"), "all")]


def start_result_flow(lang, repo, roll_str):
    student = repo.student(roll_str.upper())
    if not student:
        return (R(L(lang, f"No student found for roll number **{roll_str.upper()}**. Please check and enter it again.",
                    f"பதிவெண் **{roll_str.upper()}** உடைய மாணவர் இல்லை. சரிபார்த்து மீண்டும் உள்ளிடவும்."),
                  [B(L(lang, "Cancel", "ரத்து"), "cancel")]), {"stage": "roll"})
    text = (f"✅ " + L(lang, "Student found:", "மாணவர் கண்டறியப்பட்டார்:") + f" **{student['name']}**\n{student['department']} - {student['year']}\n\n"
            + L(lang, "Which semester marks do you want? (1 to 6, or type **all**)", "எந்த பருவ மதிப்பெண் வேண்டும்? (1 முதல் 6 அல்லது **all**)"))
    return R(text, semester_buttons(lang)), {"stage": "semester", "roll": student["roll_no"]}


def format_result(res, student, lang):
    lines = [f"📝 **{L(lang, 'Semester', 'பருவம்')} {res['semester']}** - {res['exam_session']} ({res['academic_year']})",
             f"{student['name']} | {student['roll_no']}", ""]
    for s in res["subjects"]:
        g = f" ({s['grade']})" if s.get("grade") else ""
        lines.append(f"• {s['code']} {s['name']}: {s['marks']}/{s['max']}{g}")
    lines.append(f"\n**{L(lang, 'Total', 'மொத்தம்')}: {res['total']}/{res['max_total']}** - {L(lang, 'Result', 'முடிவு')}: **{res['result']}**")
    if res.get("demo"):
        lines.append("\n⚠️ " + L(lang, "DEMO data - not real marks.", "டெமோ தரவு - உண்மையான மதிப்பெண் அல்ல."))
    return "\n".join(lines)


def show_semester(sem, roll, lang, repo):
    student = repo.student(roll)
    if sem == "all":
        results = repo.results_for(roll)
        if not results:
            return R(L(lang, "No results are available for this roll number yet.", "இந்த பதிவெண்ணுக்கு முடிவுகள் இல்லை."))
        parts = [format_result(r, student, lang) for r in results]
        return R("\n\n------\n\n".join(parts), semester_buttons(lang))
    res = repo.result(roll, sem)
    if not res:
        return R(L(lang, f"Semester {sem} result is not available for this roll number. Try another semester.",
                   f"இந்த பதிவெண்ணுக்கு பருவம் {sem} முடிவு இல்லை. வேறு பருவத்தை தேர்வு செய்யவும்."), semester_buttons(lang))
    return R(format_result(res, student, lang),
             [b for b in semester_buttons(lang) if b["send"] != str(sem)] + [B("🔁 " + L(lang, "Another roll no", "வேறு பதிவெண்"), "result")])


# ----------------------------------------------------------------- router
def respond(message, lang, state, repo, logged_in_roll=None, results_enabled=True):
    if TAMIL.search(message):
        lang = "ta"
    reply, new_state = _route(message, normalize(message), lang, state or {}, repo, logged_in_roll, results_enabled)
    reply["lang"] = lang
    return reply, new_state


def _results_off(lang):
    return R(L(lang, "Result lookup is currently switched off. Please check the official college website.",
               "தேர்வு முடிவு தற்போது நிறுத்தப்பட்டுள்ளது. கல்லூரி இணையதளத்தைப் பார்க்கவும்."))


def _route(message, t, lang, state, repo, logged_in_roll, results_enabled):
    stage = state.get("stage")

    if stage and any(has(t, w) for w in CANCEL_WORDS):
        return R(L(lang, "Okay, cancelled. What else can I help with?", "சரி, ரத்து செய்யப்பட்டது. வேறு என்ன உதவி வேண்டும்?")), {}

    # ---- multi-step result flow ----
    if stage == "roll" and ROLL_ONLY.fullmatch(message.strip()) and any(ch.isdigit() for ch in message):
        return start_result_flow(lang, repo, message.strip())
    if stage == "semester":
        sem = parse_semester(t)
        if sem is not None and not ROLL_RE.search(message):
            return show_semester(sem, state["roll"], lang, repo), state
        if not ROLL_RE.search(message) and detect_intent(t) is None:
            return R(L(lang, "Please choose a semester number (1-6) or type **all**.", "பருவ எண்ணை (1-6) தேர்வு செய்யவும் அல்லது **all** என தட்டச்சு செய்யவும்."),
                     semester_buttons(lang)), state
    # any other message leaves the flow
    state = {}

    # ---- roll number typed anywhere ----
    m = ROLL_RE.search(message)
    if m:
        if not results_enabled:
            return _results_off(lang), {}
        return start_result_flow(lang, repo, m.group(0))

    intent = detect_intent(t)
    courses = repo.courses()
    subjects = detect_subjects(t, courses)
    place = detect_place(t, repo.locations())

    # "where is canteen" / "library enga" -> map
    if any(has(t, w) for w in MAP_WORDS) and (place or intent in (None, "map")):
        return h_map(t, lang, repo), {}

    if intent == "result":
        if not results_enabled:
            return _results_off(lang), {}
        return R(L(lang, "Please enter the student **roll number** (example: 24CS001).", "மாணவரின் **பதிவெண்ணை** உள்ளிடவும் (உதாரணம்: 24CS001)."),
                 [B(L(lang, "Cancel", "ரத்து"), "cancel")]), {"stage": "roll"}
    if intent == "login":
        return h_login(lang, repo, logged_in_roll), {}
    if intent == "fees":
        return h_fees(t, lang, repo), {}
    if intent == "timing":
        return h_timing(lang, repo), {}
    if intent == "blocks":
        return h_blocks(lang, repo), {}
    if intent == "strength":
        return h_strength(lang, repo), {}
    if intent == "schemes":
        return h_schemes(lang, repo), {}
    if intent == "courses":
        if subjects:
            info = h_course_info(subjects, detect_level(t), lang, repo)
            if info:
                return info, {}
        return h_courses(lang, repo), {}
    if intent == "hostel":
        return h_simple("hostel", lang, repo, "🛏️", [B("🗺️ " + L(lang, "Show on map", "வரைபடத்தில்"), "where is hostel")]), {}
    if intent == "canteen":
        return h_simple("canteen", lang, repo, "🍽️", [B("🗺️ " + L(lang, "Show on map", "வரைபடத்தில்"), "where is canteen")]), {}
    if intent == "contact":
        return h_contact(lang, repo), {}
    if intent == "admission":
        return h_simple("admission", lang, repo, "📝"), {}
    if intent == "placement":
        return h_simple("placement", lang, repo, "💼"), {}
    if intent == "about":
        return h_simple("about", lang, repo, "🏛️"), {}
    if intent == "map":
        return h_map(t, lang, repo), {}
    if intent == "help":
        return h_help(lang), {}
    if intent == "thanks":
        return R(L(lang, "You're welcome! 😊 Ask me anything else about the college.", "மகிழ்ச்சி! 😊 கல்லூரி பற்றி வேறு எது வேண்டுமானாலும் கேளுங்கள்.")), {}
    if intent == "greeting":
        return R(L(lang, "Vanakkam! 🙏 I am the St. Joseph's College assistant. Ask about fees, timing, blocks, results, schemes and more.",
                   "வணக்கம்! 🙏 நான் செயின்ட் ஜோசப்ஸ் கல்லூரி உதவியாளர். கட்டணம், நேரம், தொகுதிகள், முடிவுகள், திட்டங்கள் பற்றி கேளுங்கள்."),
                 [B("💰 CS fees", "cs fees"), B("🕘 Timing", "college timing"), B("🗺️ Map", "campus map"), B("❓ Help", "help")]), {}

    if subjects:                                   # e.g. just "bba" or "ai"
        info = h_course_info(subjects, detect_level(t), lang, repo)
        if info:
            return info, {}

    return R(L(lang, "Sorry, I did not understand that. Try: \"CS fees\", \"college timing\", \"how many blocks\", \"government schemes\" or \"result\".",
               "மன்னிக்கவும், புரியவில்லை. இவ்வாறு கேளுங்கள்: \"CS fees\", \"college timing\", \"how many blocks\", \"government schemes\", \"result\"."),
             [B("❓ Help", "help"), B("💰 CS fees", "cs fees"), B("🕘 Timing", "college timing")]), {}
