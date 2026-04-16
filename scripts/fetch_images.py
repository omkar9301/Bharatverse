"""
Fetch verified image URLs from Wikipedia REST API and update image_map.json.
Run: py -3 scripts/fetch_images.py
"""

import json, time, urllib.request, urllib.parse, os, sys

sys.stdout.reconfigure(encoding="utf-8")

IMAGE_MAP_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)),
                               "data", "raw", "image_map.json")

# Wikipedia article name → entity ID mapping
ARTICLES = {
    "states": {
        "maharashtra":       "Mumbai",
        "rajasthan":         "Rajasthan",
        "kerala":            "Kerala",
        "tamil_nadu":        "Tamil Nadu",
        "gujarat":           "Gujarat",
        "west_bengal":       "West Bengal",
        "uttar_pradesh":     "Uttar Pradesh",
        "karnataka":         "Karnataka",
        "punjab, India":     "Punjab, India",
        "himachal_pradesh":  "Himachal Pradesh",
        "goa":               "Goa",
        "odisha":            "Odisha",
        "madhya_pradesh":    "Madhya Pradesh",
        "assam":             "Assam",
        "telangana":         "Telangana",
        "uttarakhand":       "Uttarakhand",
        "bihar":             "Bihar",
        "andhra_pradesh":    "Andhra Pradesh",
        "nagaland":          "Nagaland",
        "meghalaya":         "Meghalaya",
        "sikkim":            "Sikkim",
        "manipur":           "Manipur",
        "arunachal_pradesh": "Arunachal Pradesh",
        "mizoram":           "Mizoram",
        "tripura":           "Tripura",
        "jharkhand":         "Jharkhand",
        "chhattisgarh":      "Chhattisgarh",
        "haryana":           "Haryana",
    },
    "monuments": {
        "taj_mahal":             "Taj Mahal",
        "agra_fort":             "Agra Fort",
        "varanasi_ghats":        "Dashashwamedh Ghat",
        "ajanta_caves":          "Ajanta Caves",
        "ellora_caves":          "Ellora Caves",
        "meenakshi_temple":      "Meenakshi Amman Temple",
        "mysore_palace":         "Mysore Palace",
        "golden_temple":         "Golden Temple",
        "victoria_memorial":     "Victoria Memorial",
        "charminar":             "Charminar",
        "konark_sun_temple":     "Konark Sun Temple",
        "khajuraho":             "Khajuraho Group of Monuments",
        "hampi":                 "Hampi",
        "qutub_minar":           "Qutb Minar",
        "red_fort":              "Red Fort",
        "mahabodhi_temple":      "Mahabodhi Temple",
        "brihadeeswarar_temple": "Brihadisvara Temple",
        "hawa_mahal":            "Hawa Mahal",
        "fatehpur_sikri":        "Fatehpur Sikri",
        "elephanta_caves":       "Elephanta Caves",
        "mehrangarh_fort":       "Mehrangarh",
        "amber_fort":            "Amer Fort",
        "mahabalipuram":         "Mahabalipuram",
        "somnath_temple":        "Somnath temple",
        "hadimba_temple":        "Hadimba Temple",
    },
    "foods": {
        "vada_pav":           "Vada pav",
        "misal_pav":          "Misal pav",
        "kolhapuri_chicken":  "Kolhapuri cuisine",
        "biryani":            "Biryani",
        "hyderabadi_biryani": "Hyderabadi biryani",
        "dosa":               "Dosa (food)",
        "masala_dosa":        "Masala dosa",
        "idli_sambar":        "Idli",
        "butter_chicken":     "Butter chicken",
        "dal_makhani":        "Dal makhani",
        "sarson_da_saag":     "Sarson da saag",
        "rogan_josh":         "Rogan josh",
        "modak":              "Modak",
        "puran_poli":         "Puran poli",
        "dhokla":             "Dhokla",
        "thepla":             "Thepla",
        "rasogolla":          "Rasgulla",
        "sandesh":            "Sandesh (confectionery)",
        "pongal":             "Pongal (dish)",
        "chettinad_chicken":  "Chettinad cuisine",
        "appam":              "Appam",
        "fish_curry":         "Fish curry",
        "litti_chokha":       "Litti chokha",
        "thukpa":             "Thukpa",
        "momo":               "Momo (food)",
        "puri_sabzi":         "Puri (food)",
        "chole_bhature":      "Chole bhature",
        "dal_baati_churma":   "Dal baati churma",
        "laal_maas":          "Laal maans",
        "pyaaz_kachori":      "Kachori",
        "kerala_sadhya":      "Sadya",
        "fish_molee":         "Molee",
        "puttu_kadala":       "Puttu",
        "hilsa_mustard":      "Ilish",
        "mishti_doi":         "Mishti doi",
        "lucknowi_biryani":   "Awadhi cuisine",
        "tunday_kebab":       "Galouti kebab",
        "amritsari_kulcha":   "Kulcha",
        "bisi_bele_bath":     "Bisi bele bath",
        "duck_banana_flower": "Keral cuisine",
        "dalma":              "Dalma (dish)",
        "poha_jalebi":        "Poha",
        "smoked_pork_axone":  "Naga cuisine",
    },
    "festivals": {
        "ganesh_chaturthi":  "Ganesh Chaturthi",
        "gudi_padwa":        "Gudi Padwa",
        "durga_puja":        "Durga Puja",
        "diwali":            "Diwali",
        "holi":              "Holi",
        "navratri":          "Navratri",
        "onam":              "Onam",
        "pongal":            "Pongal (festival)",
        "baisakhi":          "Vaisakhi",
        "rath_yatra":        "Rath Yatra",
        "hornbill_festival": "Hornbill Festival",
        "pushkar_fair":      "Pushkar Fair",
        "kumbh_mela":        "Kumbh Mela",
        "bihu":              "Bihu",
        "losar":             "Losar",
        "ugadi":             "Ugadi",
        "vishu":             "Vishu",
        "puri_rath_yatra":   "Rath Yatra, Puri",
        "lohri":             "Lohri",
        "makar_sankranti":   "Makar Sankranti",
        "thrissur_pooram":   "Thrissur Pooram",
        "lavani_festival":   "Lavani",
        "desert_festival":   "Desert Festival (Rajasthan)",
        "teej":              "Teej",
        "chithirai_festival":"Chithirai festival",
        "navratri_garba":    "Garba (dance)",
        "rann_utsav":        "Rann Utsav",
        "poila_boishakh":    "Pohela Boishakh",
        "dev_deepawali":     "Dev Deepawali",
        "mysore_dasara":     "Mysore Dasara",
        "bathukamma":        "Bathukamma",
        "khajuraho_dance":   "Khajuraho Dance Festival",
    },
    "tourist_places": {
        "spiti_valley":      "Spiti Valley",
        "kasol":             "Kasol",
        "coorg":             "Kodagu district",
        "andaman_islands":   "Andaman Islands",
        "valley_of_flowers": "Valley of Flowers National Park",
        "rann_of_kutch":     "Rann of Kutch",
        "kaziranga":         "Kaziranga National Park",
        "hampi":             "Hampi",
        "darjeeling":        "Darjeeling",
        "munnar":            "Munnar",
        "jaisalmer":         "Jaisalmer",
        "leh_ladakh":        "Leh",
        "rishikesh":         "Rishikesh",
        "alleppey_backwaters":"Alleppey",
        "ranthambore":       "Ranthambore National Park",
        "gurudongmar_lake":  "Gurudongmar Lake",
        "living_root_bridges":"Living root bridges",
        "kanha_tiger_reserve":"Kanha Tiger Reserve",
        "chilika_lake":      "Chilika Lake",
        "dudhsagar_falls":   "Dudhsagar Falls",
    },
}


def fetch_wiki_thumb(article: str, size: int = 800) -> str:
    """Return a direct CDN thumbnail URL from the Wikipedia REST API."""
    encoded = urllib.parse.quote(article.replace(" ", "_"), safe="")
    url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{encoded}"
    req = urllib.request.Request(url, headers={"User-Agent": "BharatVerse/1.0 image-fetch"})
    try:
        r = urllib.request.urlopen(req, timeout=12)
        data = json.loads(r.read())
        thumb = data.get("thumbnail", {}).get("source", "")
        if thumb:
            # Upgrade to larger size by replacing the width parameter
            import re
            thumb = re.sub(r"/\d+px-", f"/{size}px-", thumb)
        return thumb
    except Exception as e:
        return ""


def main():
    with open(IMAGE_MAP_PATH, encoding="utf-8") as f:
        img_map = json.load(f)

    updated = 0
    failed = []

    for category, mapping in ARTICLES.items():
        print(f"\n=== {category.upper()} ===")
        for entity_id, article in mapping.items():
            thumb = fetch_wiki_thumb(article)
            time.sleep(0.25)  # be polite to Wikipedia
            if thumb:
                img_map[category][entity_id] = thumb
                print(f"  OK   {entity_id}")
                updated += 1
            else:
                print(f"  MISS {entity_id} (article: {article})")
                failed.append((category, entity_id, article))

    # Remove the _comment key (not valid JSON, confuses some parsers)
    img_map.pop("_comment", None)

    with open(IMAGE_MAP_PATH, "w", encoding="utf-8") as f:
        json.dump(img_map, f, ensure_ascii=False, indent=2)

    print(f"\n=== DONE: {updated} updated, {len(failed)} failed ===")
    if failed:
        print("Failed entries:")
        for cat, eid, art in failed:
            print(f"  [{cat}] {eid} — tried article: '{art}'")


if __name__ == "__main__":
    main()
