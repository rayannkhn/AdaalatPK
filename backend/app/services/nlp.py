import re
from typing import Optional

_nlp_en = None
_nlp_xx = None

CASE_PATTERNS = [
    r'\brape', r'\bmurder', r'\braped\b', r'\bkidnap', r'\bassault\b',
    r'\bmolest', r'\barrested\b', r'\bfir\b', r'\baccused\b', r'\bsuspect\b',
    r'\bstrangled\b', r'\bgang rape\b', r'\bhonour killing\b',
    r'\bdomestic violence\b', r'\bacid attack\b', r'\bchild abuse\b',
    r'\btortured\b', r'\bconvict', r'\bacquit', r'\bvictim\b',
    r'\bkilled\b', r'\bcrime\b',
]


def classify_article(title: str, text: str) -> str:
    combined = (title + " " + text).lower()
    for pattern in CASE_PATTERNS:
        if re.search(pattern, combined):
            return "case"
    return "news"


def _get_nlp_en():
    global _nlp_en
    if _nlp_en is None:
        import spacy
        try:
            _nlp_en = spacy.load("en_core_web_sm")
        except OSError:
            import subprocess
            subprocess.run(["python", "-m", "spacy", "download", "en_core_web_sm"])
            _nlp_en = spacy.load("en_core_web_sm")
    return _nlp_en


def _get_nlp_xx():
    global _nlp_xx
    if _nlp_xx is None:
        import spacy
        try:
            _nlp_xx = spacy.load("xx_ent_wiki_sm")
        except OSError:
            import subprocess
            subprocess.run(["python", "-m", "spacy", "download", "xx_ent_wiki_sm"])
            _nlp_xx = spacy.load("xx_ent_wiki_sm")
    return _nlp_xx


PAKISTAN_CITIES = [
    "karachi", "lahore", "islamabad", "rawalpindi", "faisalabad", "multan",
    "hyderabad", "peshawar", "quetta", "gujranwala", "sialkot", "sukkur",
    "larkana", "sargodha", "bahawalpur", "mingora", "dera ghazi khan",
    "sahiwal", "okara", "chaman", "turbat", "gwadar", "muridke",
]

PAKISTAN_DISTRICTS = [
    "kashmore", "shikarpur", "jaccobabad", "sanghar", "tharparkar", "umerkot",
    "killa abdullah", "pishin", "zhob", "lashkergah", "dera ismail khan",
    "bannu", "swat", "dir", "chitral", "kohistan", "diamer", "skardu",
    "ghizer", "nagar", "hunza",
]

PAKISTAN_PROVINCES = [
    "punjab", "sindh", "khyber pakhtunkhwa", "kpk", "balochistan",
    "gilgit-baltistan", "azad kashmir", "islamabad",
]


def extract_location_from_spacy(doc) -> Optional[dict]:
    if not doc:
        return None
    found_city = None
    found_province = None
    for ent in doc.ents:
        if ent.label_ == "GPE":
            text_lower = ent.text.lower()
            if text_lower in PAKISTAN_CITIES:
                found_city = ent.text.title()
            elif text_lower in PAKISTAN_PROVINCES:
                found_province = ent.text.title()
    if found_city or found_province:
        return {"city": found_city, "district": None, "province": found_province}
    return None


def _normalize_location(text: str) -> Optional[dict]:
    text_lower = text.lower()
    found_city = None
    found_district = None
    found_province = None

    for city in PAKISTAN_CITIES:
        if city in text_lower:
            found_city = city.title()
            break

    for district in PAKISTAN_DISTRICTS:
        if district in text_lower:
            found_district = district.title()
            break

    for province in PAKISTAN_PROVINCES:
        if province in text_lower:
            found_province = province.title()
            break

    if found_city or found_district or found_province:
        return {
            "city": found_city,
            "district": found_district,
            "province": found_province,
        }
    return None


def _extract_age(text: str) -> Optional[int]:
    patterns = [
        r"(\d+)\s*year\s*old",
        r"aged\s*(\d+)",
        r"(\d+)\s*years?\s*of\s*age",
        r"(\d+)\s*-year\s*-old",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return int(match.group(1))
    return None


def _extract_gender(text: str) -> Optional[str]:
    text_lower = text.lower()
    female_indicators = ["woman", "girl", "female", "mother", "daughter", "sister", "wife"]
    male_indicators = ["man", "boy", "male", "father", "son", "brother", "husband"]
    for word in female_indicators:
        if word in text_lower:
            return "female"
    for word in male_indicators:
        if word in text_lower:
            return "male"
    return None


def _extract_case_number(text: str) -> Optional[str]:
    patterns = [
        r"FIR\s*No\.?\s*[\w/-]+",
        r"case\s*No\.?\s*[\w/-]+",
        r"Crime\s*No\.?\s*[\w/-]+",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(0)
    return None


STATUS_KEYWORDS = {
    "fir": "fir_filed",
    "arrested": "arrested",
    "charged": "arrested",
    "trial": "trial",
    "court": "trial",
    "convict": "verdict",
    "convicted": "verdict",
    "acquit": "verdict",
    "acquitted": "verdict",
    "sentenced": "verdict",
    "appeal": "appeal",
}


def _detect_status(text: str) -> Optional[str]:
    text_lower = text.lower()
    for keyword, status in STATUS_KEYWORDS.items():
        if keyword in text_lower:
            return status
    return None


def extract_entities(title: str, text: str) -> dict:
    content = title + " " + text

    try:
        doc_en = _get_nlp_en()(content[:10000])
    except Exception:
        doc_en = None

    try:
        doc_xx = _get_nlp_xx()(content[:10000])
    except Exception:
        doc_xx = None

    persons = []
    if doc_en:
        for ent in doc_en.ents:
            if ent.label_ == "PERSON":
                persons.append(ent.text)
    if doc_xx:
        for ent in doc_xx.ents:
            if ent.label_ == "PER" and ent.text not in persons:
                persons.append(ent.text)

    victim_name = None
    accused_name = None

    victim_keywords = ["victim", "survivor", "deceased"]
    accused_keywords = ["accused", "suspect", "culprit", "arrested"]

    for person in persons:
        person_lower = person.lower()
        sentence_with_person = None
        if doc_en:
            for sent in doc_en.sents:
                if person in sent.text:
                    sentence_with_person = sent.text.lower()
                    break

        if sentence_with_person:
            if any(kw in sentence_with_person for kw in accused_keywords):
                accused_name = person
            elif any(kw in sentence_with_person for kw in victim_keywords):
                victim_name = person

    if not victim_name and persons:
        victim_name = persons[0]
    if not accused_name and len(persons) > 1:
        accused_name = persons[1]

    spacy_location = extract_location_from_spacy(doc_en) or extract_location_from_spacy(doc_xx)
    location = spacy_location or _normalize_location(content)
    age = _extract_age(content)
    gender = _extract_gender(content)
    case_number = _extract_case_number(content)

    return {
        "victim_name": victim_name,
        "accused_name": accused_name,
        "victim_age": age,
        "victim_gender": gender,
        "location_city": location["city"] if location else None,
        "location_district": location["district"] if location else None,
        "location_province": location["province"] if location else None,
        "case_number": case_number,
    }
