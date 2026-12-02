import math
from datetime import date, datetime, timedelta, timezone
from typing import Any, Dict, List


# ==============================================================================
# 1. VASTU SHASTRA TRADITIONAL CULTURAL ANALYSIS ENGINE
# ==============================================================================

VASTU_IDEAL_ZONES = {
    "main_entrance": {
        "ideal": ["Northeast", "North", "East"],
        "acceptable": ["Northwest"],
        "label_en": "Main Entrance",
        "label_kn": "ಮುಖ್ಯ ದ್ವಾರ",
        "label_hi": "मुख्य द्वार",
        "reason_en": "Tradition favors North/East/Northeast for morning sunlight and welcoming circulation.",
        "reason_kn": "ಬೆಳಗಿನ ಸೂರ್ಯನ ಬೆಳಕು ಮತ್ತು ಸುಲಭ ಸಂಚಾರಕ್ಕಾಗಿ ಉತ್ತರ/ಪೂರ್ವ/ಈಶಾನ್ಯ ದಿಕ್ಕುಗಳನ್ನು ಶಾಸ್ತ್ರದಲ್ಲಿ ಶ್ರೇಷ್ಠವೆಂದು ಪರಿಗಣಿಸಲಾಗುತ್ತದೆ.",
        "reason_hi": "सुबह की धूप और सुगम प्रवेश के लिए उत्तर, पूर्व या ईशान (उत्तर-पूर्व) को पारंपरिक रूप से उत्तम माना जाता है।",
    },
    "kitchen_location": {
        "ideal": ["Southeast"],
        "acceptable": ["Northwest"],
        "label_en": "Kitchen (Agneya)",
        "label_kn": "ಅಡುಗೆ ಮನೆ (ಆಗ್ನೇಯ)",
        "label_hi": "रसोई घर (आग्नेय)",
        "reason_en": "Southeast (Agni corner) is traditionally preferred; Northwest is a recognized traditional alternative. Always prioritize chimney exhaust and cross-ventilation.",
        "reason_kn": "ಆಗ್ನೇಯ (ಅಗ್ನಿ ಮೂಲ) ಅಡುಗೆ ಮನೆಗೆ ಪ್ರಮುಖವಾಗಿದೆ; ವಾಯವ್ಯ ಪರ್ಯಾಯವಾಗಿದೆ. ಚಿಮಣಿ ಮತ್ತು ಗಾಳಿ-ಬೆಳಕು ಸುರಕ್ಷತೆ ಅತ್ಯಗತ್ಯ.",
        "reason_hi": "दक्षिण-पूर्व (आग्नेय कोण) रसोई के लिए पारंपरिक रूप से श्रेष्ठ है; उत्तर-पश्चिम (वायव्य) वैकल्पिक है। चिमनी और वेंटिलेशन को प्राथमिकता दें।",
    },
    "master_bedroom_location": {
        "ideal": ["Southwest"],
        "acceptable": ["South", "West"],
        "label_en": "Master Bedroom (Nairutya)",
        "label_kn": "ಮುಖ್ಯ ಮಲಗುವ ಕೋಣೆ (ನೈಋತ್ಯ)",
        "label_hi": "मास्टर बेडरूम (नैऋत्य)",
        "reason_en": "Southwest is traditionally linked with stability and quiet rest away from harsh morning glare.",
        "reason_kn": "ನೈಋತ್ಯ ದಿಕ್ಕನ್ನು ಸ್ಥಿರತೆ ಮತ್ತು ವಿಶ್ರಾಂತಿಗೆ ಸೂಕ್ತವೆಂದು ಪರಿಗಣಿಸಲಾಗುತ್ತದೆ.",
        "reason_hi": "दक्षिण-पश्चिम को स्थिरता और शांत विश्राम के लिए पारंपरिक रूप से उपयुक्त माना जाता है।",
    },
    "other_bedrooms_location": {
        "ideal": ["Northwest", "West", "South"],
        "acceptable": ["East"],
        "label_en": "Children / Guest Bedrooms",
        "label_kn": "ಮಕ್ಕಳ / ಅತಿಥಿ ಕೋಣೆ",
        "label_hi": "बच्चों / अतिथि का कमरा",
        "reason_en": "Northwest or West provides balanced afternoon daylight and good airflow for study & rest.",
        "reason_kn": "ವಾಯವ್ಯ ಅಥವಾ ಪಶ್ಚಿಮ ದಿಕ್ಕು ಓದು ಮತ್ತು ವಿಶ್ರಾಂತಿಗೆ ಉತ್ತಮ ಗಾಳಿ-ಬೆಳಕು ನೀಡುತ್ತದೆ.",
        "reason_hi": "उत्तर-पश्चिम या पश्चिम दिशा अध्ययन और विश्राम के लिए संतुलित प्रकाश और वायु देती है।",
    },
    "pooja_room_location": {
        "ideal": ["Northeast"],
        "acceptable": ["East", "North"],
        "label_en": "Pooja / Prayer Space",
        "label_kn": "ಪೂಜಾ ಕೋಣೆ (ಈಶಾನ್ಯ)",
        "label_hi": "पूजा कक्ष (ईशान)",
        "reason_en": "Northeast (Ishanya) receives gentle early morning light, traditionally valued for quiet contemplation.",
        "reason_kn": "ಈಶಾನ್ಯ ದಿಕ್ಕು ಬೆಳಗಿನ ಮೃದು ಬೆಳಕನ್ನು ಪಡೆಯುವುದರಿಂದ ಪ್ರಾರ್ಥನೆಗೆ ಪ್ರಶಸ್ತವಾಗಿದೆ.",
        "reason_hi": "ईशान कोण में सुबह की सौम्य रोशनी आती है, जो ध्यान व प्रार्थना के लिए पारंपरिक रूप से शुभ है।",
    },
    "living_room_location": {
        "ideal": ["Northeast", "North", "East"],
        "acceptable": ["Northwest", "Center"],
        "label_en": "Living Room",
        "label_kn": "ಹಾಲ್ / ಲಿವಿಂಗ್ ರೂಮ್",
        "label_hi": "बैठक / लिविंग रूम",
        "reason_en": "North/East placement maximizes natural daytime illumination without heavy afternoon heat.",
        "reason_kn": "ಉತ್ತರ ಅಥವಾ ಪೂರ್ವ ದಿಕ್ಕಿನಲ್ಲಿ ಲಿವಿಂಗ್ ರೂಮ್ ಇದ್ದರೆ ಹಗಲಿನಲ್ಲಿ ಉತ್ತಮ ನೈಸರ್ಗಿಕ ಬೆಳಕು ದೊರೆಯುತ್ತದೆ.",
        "reason_hi": "उत्तर या पूर्व में लिविंग रूम दिन के समय प्राकृतिक रोशनी और कम गर्मी सुनिश्चित करता है।",
    },
    "staircase_location": {
        "ideal": ["South", "West", "Southwest"],
        "acceptable": ["Northwest"],
        "label_en": "Staircase",
        "label_kn": "ಮೆಟ್ಟಿಲುಗಳು",
        "label_hi": "सीढ़ियाँ",
        "reason_en": "South or West placement keeps the Northeast corner light and structurally open; ensure compliant riser/tread ergonomics.",
        "reason_kn": "ದಕ್ಷಿಣ ಅಥವಾ ಪಶ್ಚಿಮದಲ್ಲಿ ಮೆಟ್ಟಿಲುಗಳಿದ್ದರೆ ಈಶಾನ್ಯ ಭಾಗ ತೆರೆದಿರಲು ಸಹಾಯವಾಗುತ್ತದೆ.",
        "reason_hi": "दक्षिण या पश्चिम में सीढ़ियाँ रखने से उत्तर-पूर्व खुला रहता है; हमेशा मानक स्टेप ऊँचाई और रेलिंग सुरक्षा का पालन करें।",
    },
    "bathroom_location": {
        "ideal": ["Northwest", "West"],
        "acceptable": ["South", "Southeast"],
        "label_en": "Bathrooms & Toilets",
        "label_kn": "ಸ್ನಾನಗೃಹ ಮತ್ತು ಶೌಚಾಲಯ",
        "label_hi": "बाथरूम और शौचालय",
        "reason_en": "Northwest or West aids afternoon drying and sanitary shaft grouping; avoid adjacent walls to Pooja or kitchen stove.",
        "reason_kn": "ವಾಯವ್ಯ ಅಥವಾ ಪಶ್ಚಿಮ ದಿಕ್ಕು ನೈರ್ಮಲ್ಯ ಮತ್ತು ಗಾಳಿಯ ಸಂಚಾರಕ್ಕೆ ಅನುಕೂಲಕರ.",
        "reason_hi": "उत्तर-पश्चिम या पश्चिम दिशा स्वच्छता और वेंटिलेशन के लिए व्यावहारिक है।",
    },
    "water_tank_borewell": {
        "ideal": ["Northeast", "North", "East"],
        "acceptable": ["Northwest"],
        "label_en": "Underground Sump / Borewell",
        "label_kn": "ನೀರಿನ ಸಂಪ್ / ಬೋರ್‌ವೆಲ್",
        "label_hi": "भूमिगत टैंक / बोरवेल",
        "reason_en": "Northeast/North is traditional for underground water; keep overhead tank in Southwest/West only after structural load verification.",
        "reason_kn": "ನೆಲದಡಿಯ ನೀರಿನ ಸಂಪ್ ಈಶಾನ್ಯ/ಉತ್ತರದಲ್ಲಿ ಸೂಕ್ತ; ಮೇಲ್ಛಾವಣಿ ಟ್ಯಾಂಕ್‌ಗೆ ಸ್ಟ್ರಕ್ಚರಲ್ ಲೋಡ್ ಪರಿಶೀಲನೆ ಅಗತ್ಯ.",
        "reason_hi": "भूमिगत जल के लिए ईशान/उत्तर पारंपरिक है; छत की टंकी हमेशा स्ट्रक्चरल भार जांच के बाद रखें।",
    },
    "septic_tank_location": {
        "ideal": ["Northwest", "North"],
        "acceptable": ["West"],
        "label_en": "Septic Tank",
        "label_kn": "ಸೆಪ್ಟಿಕ್ ಟ್ಯಾಂಕ್",
        "label_hi": "सेप्टिक टैंक",
        "reason_en": "Northwest keeps waste disposal separated from Northeast drinking water sources by at least 15-20 ft for hygiene.",
        "reason_kn": "ನೀರಿನ ಮೂಲಗಳಿಂದ ದೂರವಿಡಲು ವಾಯವ್ಯ ದಿಕ್ಕು ನೈರ್ಮಲ್ಯದ ದೃಷ್ಟಿಯಿಂದಲೂ ಸುರಕ್ಷಿತ.",
        "reason_hi": "पेयजल स्रोत से सुरक्षित दूरी बनाए रखने के लिए उत्तर-पश्चिम स्वच्छता की दृष्टि से भी बेहतर है।",
    },
}


def analyze_vastu_layout(inputs: Dict[str, Any]) -> Dict[str, Any]:
    lang = inputs.get("language", "en")
    assessments: List[Dict[str, Any]] = []
    remedies: List[str] = []
    total_points = 0
    max_points = len(VASTU_IDEAL_ZONES) * 10

    for key, rule in VASTU_IDEAL_ZONES.items():
        chosen = inputs.get(key, "Center")
        if chosen in rule["ideal"]:
            status = "Optimal"
            pts = 10
        elif chosen in rule["acceptable"]:
            status = "Acceptable"
            pts = 7
        else:
            status = "Needs Attention"
            pts = 4
            remedies.append(
                f"{rule['label_en']}: Currently placed in {chosen}. Traditional preference is {', '.join(rule['ideal'])}. "
                f"Non-structural adjustments include color balance, proper ventilation, and ergonomic furniture orientation."
            )
        total_points += pts

        reason_key = f"reason_{lang}" if f"reason_{lang}" in rule else "reason_en"
        label_key = f"label_{lang}" if f"label_{lang}" in rule else "label_en"
        assessments.append(
            {
                "zone_key": key,
                "label": rule[label_key],
                "label_en": rule["label_en"],
                "selected_direction": chosen,
                "ideal_directions": rule["ideal"],
                "acceptable_directions": rule["acceptable"],
                "status": status,
                "score_out_of_10": pts,
                "guidance": rule[reason_key],
            }
        )

    kitchen_dir = inputs.get("kitchen_location", "Southeast")
    if kitchen_dir == "Southeast":
        kitchen_status = "Preferred Agneya (Southeast) Zone"
    elif kitchen_dir == "Northwest":
        kitchen_status = "Recognized Alternative Vayavya (Northwest) Zone"
    else:
        kitchen_status = f"Non-traditional ({kitchen_dir}) — Consider SE or NW if layout permits without compromising exhaust/plumbing"

    kitchen_analysis = {
        "selected_location": kitchen_dir,
        "status": kitchen_status,
        "preferred_zone": "Southeast (Agneya / Agni corner)",
        "alternative_zone": "Northwest (Vayavya corner)",
        "stove_and_platform": "Place cooking platform along East or South wall so cook faces East (or North in NW kitchen).",
        "sink_and_water": "Place sink and drinking water filter in the Northeast corner of the kitchen, separated from the stove by at least 2-3 ft.",
        "ventilation_and_safety": "Mandatory mechanical chimney/exhaust duct to exterior, non-slip matte flooring, gas cylinder ventilation louver, and fire-retardant backsplash.",
        "multilingual": {
            "en": "Southeast (Agni) is preferred; Northwest is an accepted alternative. Face East while cooking and keep sink in kitchen NE. Never block kitchen ventilation or fire egress.",
            "kn": "ಅಡುಗೆ ಮನೆಗೆ ಆಗ್ನೇಯ (ಅಗ್ನಿ ಮೂಲೆ) ಶ್ರೇಷ್ಠ; ವಾಯವ್ಯ ಪರ್ಯಾಯವಾಗಿದೆ. ಪೂರ್ವಾಭಿಮುಖವಾಗಿ ಅಡುಗೆ ಮಾಡುವುದು ಮತ್ತು ಈಶಾನ್ಯದಲ್ಲಿ ಸಿಂಕ್ ಇಡುವುದು ರೂಢಿ. ಗಾಳಿ-ಬೆಳಕು ಮತ್ತು ಅಗ್ನಿ ಸುರಕ್ಷತೆಗೆ ಆದ್ಯತೆ ನೀಡಿ.",
            "hi": "रसोई के लिए आग्नेय (दक्षिण-पूर्व) श्रेष्ठ और वायव्य (उत्तर-पश्चिम) मान्य विकल्प है। पूर्व मुख करके पकाएँ और सिंक उत्तर-पूर्व में रखें। वेंटिलेशन व गैस सुरक्षा से कभी समझौता न करें।",
        },
    }

    overall_score = round((total_points / max_points) * 100, 1)
    engineering_safety_notes = [
        "Vastu Shastra is traditional cultural guidance, not scientifically validated structural engineering.",
        "Never relocate structural columns, shear walls, septic lines, or fire exits purely for Vastu if it weakens structural safety or violates NBC/municipal bylaws.",
        "Maintain minimum 15-20 ft separation between septic soak pit and borewell/drinking sump regardless of directional placement.",
        "Ensure all kitchens and wet areas have unobstructed exterior ventilation shafts and fire-safe electrical wiring (RCCB + earthing).",
    ]

    return {
        "overall_score": overall_score,
        "kitchen_analysis": kitchen_analysis,
        "zone_assessments": assessments,
        "remedies": remedies if remedies else ["Layout aligns strongly with traditional directional zones while maintaining practical circulation."],
        "engineering_safety_notes": engineering_safety_notes,
        "language": lang,
        "disclaimer": "Traditional cultural guidance only. Never compromise structural safety, sanitation, ventilation, fire safety, or building codes.",
    }


# ==============================================================================
# 2. ASTRONOMICAL HINDU PANCHANGA ENGINE (Meeus + Lahiri Ayanamsa)
# ==============================================================================

NAKSHATRAS = [
    ("Ashwini", "ಅಶ್ವಿನಿ", "अश्विनी"), ("Bharani", "ಭರಣಿ", "भरणी"), ("Krittika", "ಕೃತ್ತಿಕಾ", "कृत्तिका"),
    ("Rohini", "ರೋಹಿಣಿ", "रोहिणी"), ("Mrigashira", "ಮೃಗಶಿರ", "मृगशिरा"), ("Ardra", "ಆರ್ದ್ರಾ", "आर्द्रा"),
    ("Punarvasu", "ಪುನರ್ವಸು", "पुनर्वसु"), ("Pushya", "ಪುಷ್ಯ", "पुष्य"), ("Ashlesha", "ಆಶ್ಲೇಷ", "आश्लेषा"),
    ("Magha", "ಮಘ", "मघा"), ("Purva Phalguni", "ಪೂರ್ವ ಫಲ್ಗುಣಿ", "पूर्व फाल्गुनी"), ("Uttara Phalguni", "ಉತ್ತರ ಫಲ್ಗುಣಿ", "उत्तर फाल्गुनी"),
    ("Hasta", "ಹಸ್ತ", "हस्त"), ("Chitra", "ಚಿತ್ರಾ", "चित्रा"), ("Swati", "ಸ್ವಾತಿ", "स्वाति"),
    ("Vishakha", "ವಿಶಾಖ", "विशाखा"), ("Anuradha", "ಅನುರಾಧ", "अनुराधा"), ("Jyeshtha", "ಜ್ಯೇಷ್ಠ", "ज्येष्ठा"),
    ("Mula", "ಮೂಲ", "मूल"), ("Purva Ashadha", "ಪೂರ್ವಾಷಾಢ", "पूर्वाषाढ़ा"), ("Uttara Ashadha", "ಉತ್ತರಾಷಾಢ", "उत्तराषाढ़ा"),
    ("Shravana", "ಶ್ರವಣ", "श्रवण"), ("Dhanishta", "ಧನಿಷ್ಠ", "धनिष्ठा"), ("Shatabhisha", "ಶತಭಿಷ", "शतभिषा"),
    ("Purva Bhadrapada", "ಪೂರ್ವ ಭಾದ್ರಪದ", "पूर्व भाद्रपद"), ("Uttara Bhadrapada", "ಉತ್ತರ ಭಾದ್ರಪದ", "उत्तर भाद्रपद"), ("Revati", "ರೇವತಿ", "रेवती"),
]

TITHI_NAMES = [
    "Pratipada", "Dwitiya", "Tritiya", "Chaturthi", "Panchami",
    "Shashthi", "Saptami", "Ashtami", "Navami", "Dashami",
    "Ekadashi", "Dwadashi", "Trayodashi", "Chaturdashi", "Purnima",
    "Pratipada", "Dwitiya", "Tritiya", "Chaturthi", "Panchami",
    "Shashthi", "Saptami", "Ashtami", "Navami", "Dashami",
    "Ekadashi", "Dwadashi", "Trayodashi", "Chaturdashi", "Amavasya",
]

YOGAS = [
    "Vishkambha", "Priti", "Ayushman", "Saubhagya", "Shobhana", "Atiganda", "Sukarma", "Dhriti", "Shula",
    "Ganda", "Vriddhi", "Dhruva", "Vyaghata", "Harshana", "Vajra", "Siddhi", "Vyatipata", "Variyan",
    "Parigha", "Shiva", "Siddha", "Sadhya", "Shubha", "Shukla", "Brahma", "Indra", "Vaidhriti",
]

KARANAS_MOVABLE = ["Bava", "Balava", "Kaulava", "Taitila", "Garaja", "Vanija", "Vishti (Bhadra)"]

VARAS = [
    ("Monday", "ಸೋಮವಾರ", "सोमवार"),
    ("Tuesday", "ಮಂಗಳವಾರ", "मंगलवार"),
    ("Wednesday", "ಬುಧವಾರ", "बुधवार"),
    ("Thursday", "ಗುರುವಾರ", "गुरुवार"),
    ("Friday", "ಶುಕ್ರವಾರ", "शुक्रवार"),
    ("Saturday", "ಶನಿವಾರ", "शनिवार"),
    ("Sunday", "ರವಿವಾರ", "रविवार"),
]

AUSPICIOUS_NAKSHATRAS_CONSTRUCTION = {
    "Rohini", "Mrigashira", "Pushya", "Uttara Phalguni", "Hasta", "Chitra",
    "Swati", "Anuradha", "Uttara Ashadha", "Shravana", "Dhanishta", "Uttara Bhadrapada", "Revati",
}
AUSPICIOUS_TITHIS_NUM = {2, 3, 5, 7, 10, 11, 12, 13, 17, 18, 20, 22, 25}  # 1-indexed within 30


def _julian_day(d: date, utc_hour: float = 0.5) -> float:
    # 0.5 UTC ~= 06:00 IST (sunrise reference)
    y, m = d.year, d.month
    if m <= 2:
        y -= 1
        m += 12
    a = y // 100
    b = 2 - a + (a // 4)
    return int(365.25 * (y + 4716)) + int(30.6001 * (m + 1)) + d.day + utc_hour / 24.0 + b - 1524.5


def _solar_lunar_sidereal(jd: float) -> tuple[float, float]:
    t = (jd - 2451545.0) / 36525.0
    # Sun tropical longitude (Meeus low-precision ~0.01 deg)
    l0 = (280.46646 + 36000.76983 * t + 0.0003032 * t * t) % 360.0
    m = math.radians((357.52911 + 35999.05029 * t - 0.0001537 * t * t) % 360.0)
    c = (
        (1.914602 - 0.004817 * t - 0.000014 * t * t) * math.sin(m)
        + (0.019993 - 0.000101 * t) * math.sin(2 * m)
        + 0.000289 * math.sin(3 * m)
    )
    sun_trop = (l0 + c) % 360.0

    # Moon tropical longitude (Meeus primary terms)
    lp = (218.3164477 + 481267.88123421 * t) % 360.0
    d = math.radians((297.8501921 + 445267.1114034 * t) % 360.0)
    mp = math.radians((134.9633964 + 477198.8675055 * t) % 360.0)
    f = math.radians((93.2720950 + 483202.0175233 * t) % 360.0)
    moon_corr = (
        6.288774 * math.sin(mp)
        + 1.274027 * math.sin(2 * d - mp)
        + 0.658314 * math.sin(2 * d)
        + 0.213618 * math.sin(2 * mp)
        - 0.185116 * math.sin(m)
        - 0.114332 * math.sin(2 * f)
    )
    moon_trop = (lp + moon_corr) % 360.0

    # Lahiri Chitrapaksha Ayanamsa (~23.853 deg at J2000 + 50.29"/yr)
    years_since_2000 = (jd - 2451545.0) / 365.25
    ayanamsa = 23.853 + (50.29 * years_since_2000) / 3600.0

    sun_sid = (sun_trop - ayanamsa) % 360.0
    moon_sid = (moon_trop - ayanamsa) % 360.0
    return sun_sid, moon_sid


def compute_panchanga_for_date(d: date, lat: float, lon: float, regional_calendar: str, lang: str) -> Dict[str, Any]:
    # Sunrise approximation at 06:00 local solar time -> UTC hour = 6 - lon/15
    utc_hour = max(0.0, 6.0 - lon / 15.0)
    jd = _julian_day(d, utc_hour)
    sun_sid, moon_sid = _solar_lunar_sidereal(jd)

    diff = (moon_sid - sun_sid) % 360.0
    tithi_idx = int(diff // 12.0)  # 0..29
    tithi_num = tithi_idx + 1
    paksha = "Shukla Paksha" if tithi_idx < 15 else "Krishna Paksha"
    tithi_name = TITHI_NAMES[tithi_idx]

    nak_idx = int(moon_sid // (360.0 / 27.0)) % 27
    nak_en, nak_kn, nak_hi = NAKSHATRAS[nak_idx]

    yoga_idx = int(((sun_sid + moon_sid) % 360.0) // (360.0 / 27.0)) % 27
    yoga_name = YOGAS[yoga_idx]

    karana_idx = int(diff // 6.0)
    if karana_idx == 0:
        karana_name = "Kimstughna"
    elif karana_idx >= 57:
        karana_name = ["Shakuni", "Chatushpada", "Naga"][min(karana_idx - 57, 2)]
    else:
        karana_name = KARANAS_MOVABLE[(karana_idx - 1) % 7]

    vara_en, vara_kn, vara_hi = VARAS[d.weekday()]
    rahu_slots = {
        0: "07:30 - 09:00",
        1: "15:00 - 16:30",
        2: "12:00 - 13:30",
        3: "13:30 - 15:00",
        4: "10:30 - 12:00",
        5: "09:00 - 10:30",
        6: "16:30 - 18:00",
    }

    is_good_nak = nak_en in AUSPICIOUS_NAKSHATRAS_CONSTRUCTION
    is_good_tithi = tithi_num in AUSPICIOUS_TITHIS_NUM
    is_good_vara = d.weekday() in {0, 2, 3, 4}  # Mon, Wed, Thu, Fri
    auspicious_score = (40 if is_good_nak else 15) + (35 if is_good_tithi else 10) + (25 if is_good_vara else 10)

    nak_display = {"en": nak_en, "kn": f"{nak_kn} ({nak_en})", "hi": f"{nak_hi} ({nak_en})"}.get(lang, nak_en)
    vara_display = {"en": vara_en, "kn": f"{vara_kn} ({vara_en})", "hi": f"{vara_hi} ({vara_en})"}.get(lang, vara_en)

    summary_map = {
        "en": f"{vara_display}, {paksha} {tithi_name}, {nak_display} Nakshatra, {yoga_name} Yoga, {karana_name} Karana.",
        "kn": f"{vara_display}, {paksha} {tithi_name} ತಿಥಿ, {nak_display} ನಕ್ಷತ್ರ, {yoga_name} ಯೋಗ, {karana_name} ಕರಣ ({regional_calendar} ಪದ್ಧತಿ).",
        "hi": f"{vara_display}, {paksha} {tithi_name} तिथि, {nak_display} नक्षत्र, {yoga_name} योग, {karana_name} करण ({regional_calendar} पंचांग).",
    }

    return {
        "date": d.isoformat(),
        "tithi": f"{paksha} {tithi_name}",
        "tithi_number": tithi_num,
        "vara": vara_display,
        "nakshatra": nak_display,
        "nakshatra_en": nak_en,
        "yoga": yoga_name,
        "karana": karana_name,
        "rahu_kalam": rahu_slots[d.weekday()],
        "abhijit_muhurta": "11:52 - 12:40 (Local Mean Time approx.)",
        "sun_sidereal_deg": round(sun_sid, 2),
        "moon_sidereal_deg": round(moon_sid, 2),
        "auspicious_score": auspicious_score,
        "summary": summary_map.get(lang, summary_map["en"]),
    }


def generate_panchanga_report(
    target_date: date,
    location_name: str,
    lat: float,
    lon: float,
    regional_calendar: str = "Amanta",
    language: str = "en",
) -> Dict[str, Any]:
    today_data = compute_panchanga_for_date(target_date, lat, lon, regional_calendar, language)

    auspicious_dates: List[Dict[str, Any]] = []
    for offset in range(1, 61):
        cand_date = target_date + timedelta(days=offset)
        p = compute_panchanga_for_date(cand_date, lat, lon, regional_calendar, language)
        if p["auspicious_score"] >= 85:
            ceremonies = []
            if p["nakshatra_en"] in {"Rohini", "Mrigashira", "Pushya", "Hasta", "Uttara Phalguni", "Uttara Ashadha", "Uttara Bhadrapada", "Revati"}:
                ceremonies.extend(["Bhoomi Pooja", "Foundation Laying", "Griha Pravesh"])
            else:
                ceremonies.extend(["Construction Commencement", "Bhoomi Poojan"])
            auspicious_dates.append(
                {
                    "date": p["date"],
                    "vara": p["vara"],
                    "tithi": p["tithi"],
                    "nakshatra": p["nakshatra"],
                    "score": p["auspicious_score"],
                    "recommended_for": ceremonies,
                }
            )
        if len(auspicious_dates) >= 8:
            break

    return {
        "target_date": target_date.isoformat(),
        "location_name": location_name,
        "latitude": lat,
        "longitude": lon,
        "regional_calendar": regional_calendar,
        "language": language,
        "computed_at_utc": datetime.now(timezone.utc).isoformat(),
        "calculation_source": "Astronomical Solar/Lunar Ephemeris (Meeus) with Lahiri Chitrapaksha Ayanamsa (Sunrise Reference)",
        "panchanga_data": today_data,
        "auspicious_dates": auspicious_dates,
        "disclaimer": "Astronomical Panchanga calculations are provided for cultural planning. Consult a local Panchanga scholar for family-specific Muhurta, and never delay urgent structural safety measures.",
    }
