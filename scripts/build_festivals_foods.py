"""
BharatVerse — Phase 1 Script 2/4: Festivals & Foods Dataset Builder
Generates festivals.json and foods.json with rich cultural data
Run: python build_festivals_foods.py
"""

import json, os, random

# ─────────────────────────────────────────────
# FESTIVALS DATA
# ─────────────────────────────────────────────

FESTIVALS_DATA = [
    # MAHARASHTRA
    {"id": "ganesh_chaturthi", "name": "Ganesh Chaturthi", "state_id": "maharashtra",
     "month": "August-September", "season": "Monsoon", "duration_days": 10,
     "type": "Religious", "significance": "Celebrates the birth of Lord Ganesha. Massive public celebrations with clay idols, processions, and eventual immersion in the sea. Mumbai's Lalbaugcha Raja draws millions.",
     "regional_variations": "Pune's celebrations are the grandest; each neighbourhood has its own pandal (temporary shrine).",
     "rituals": ["Idol installation", "Aarti twice daily", "Modak offerings", "Immersion procession"],
     "popularity_score": 9.5, "unesco_recognized": False, "tags": ["religious", "music", "food", "procession"]},

    {"id": "gudi_padwa", "name": "Gudi Padwa", "state_id": "maharashtra",
     "month": "March-April", "season": "Spring", "duration_days": 1,
     "type": "New Year", "significance": "Maharashtrian New Year marking the beginning of spring. Gudis (silk-decorated bamboo poles) are erected outside homes. Traditional processions called shobha yatras move through cities.",
     "regional_variations": "In Konkan, raw mango and neem leaves are central. Goa celebrates it as Samvatsara Padavo.",
     "rituals": ["Gudi erection at sunrise", "Oil bath", "Neem-jaggery prasad", "New clothes"],
     "popularity_score": 7.8, "unesco_recognized": False, "tags": ["new year", "spring", "tradition"]},

    {"id": "lavani_festival", "name": "Maharashtra Lavani Festival", "state_id": "maharashtra",
     "month": "February", "season": "Winter", "duration_days": 3,
     "type": "Cultural", "significance": "Celebrates the traditional folk dance-drama Lavani, known for its power and vividness. Performed by women in nine-yard sarees, it blends devotion and sensuality.",
     "regional_variations": "Pune hosts the main state festival; Kolhapur has its own strong tradition.",
     "rituals": ["Lavani performances", "Tambat (copper) craft exhibition", "Folk music concerts"],
     "popularity_score": 7.2, "unesco_recognized": False, "tags": ["dance", "folk art", "women", "music"]},

    # RAJASTHAN
    {"id": "pushkar_fair", "name": "Pushkar Camel Fair", "state_id": "rajasthan",
     "month": "October-November", "season": "Autumn", "duration_days": 5,
     "type": "Cultural-Religious", "significance": "One of the world's largest camel fairs, coinciding with Kartik Purnima. Over 50,000 camels, horses, and cattle traded. Includes camel races, turban-tying contests, and moustache competitions.",
     "regional_variations": "The fair is in Pushkar town; the holy lake is central to religious activities.",
     "rituals": ["Camel trading", "Holy lake bathing on Kartik Purnima", "Folk performances", "Puppet shows"],
     "popularity_score": 9.2, "unesco_recognized": False, "tags": ["camels", "trade", "religious", "cultural"]},

    {"id": "desert_festival", "name": "Desert Festival", "state_id": "rajasthan",
     "month": "January-February", "season": "Winter", "duration_days": 3,
     "type": "Cultural", "significance": "Held against the golden backdrop of the Sam Sand Dunes near Jaisalmer. Features camel polo, turban-tying, folk music by Manganiyars and Langas, fire dances, and the Mr. Desert competition.",
     "regional_variations": "Jaisalmer-specific; the fort and sand dunes are integral to the experience.",
     "rituals": ["Camel safari", "Folk concert under stars", "Turban competition", "Ghoomar dance"],
     "popularity_score": 9.0, "unesco_recognized": False, "tags": ["desert", "music", "dance", "camels"]},

    {"id": "teej", "name": "Teej", "state_id": "rajasthan",
     "month": "July-August", "season": "Monsoon", "duration_days": 2,
     "type": "Religious", "significance": "Women's festival worshipping Goddess Parvati and celebrating the union of Shiva-Parvati. Women wear green clothes, fast, apply mehndi, and swing on flower-decorated jhulas.",
     "regional_variations": "Celebrated across North India; Rajasthan and Jaipur's processions are most elaborate.",
     "rituals": ["Fasting", "Mehndi application", "Swinging on jhulas", "Procession of Parvati idol"],
     "popularity_score": 8.0, "unesco_recognized": False, "tags": ["women", "religious", "monsoon", "mehndi"]},

    # KERALA
    {"id": "onam", "name": "Onam", "state_id": "kerala",
     "month": "August-September", "season": "Monsoon", "duration_days": 10,
     "type": "Harvest", "significance": "Kerala's most important festival celebrating the mythical return of King Mahabali. Marked by elaborate flower carpets (Pookalam), boat races (Vallam Kali), Kathakali performances, and the grand Onasadya feast of 26+ dishes.",
     "regional_variations": "Thrissur's Athachamayam procession is the official state opening; Alleppey's snake boat race is globally famous.",
     "rituals": ["Pookalam flower carpet", "Onasadya feast", "Vallam Kali boat race", "Thiruvathira dance"],
     "popularity_score": 9.8, "unesco_recognized": False, "tags": ["harvest", "feast", "boat race", "flowers", "dance"]},

    {"id": "thrissur_pooram", "name": "Thrissur Pooram", "state_id": "kerala",
     "month": "April-May", "season": "Summer", "duration_days": 1,
     "type": "Temple Festival", "significance": "The mother of all temple festivals in India. Dozens of elephants adorned with golden caparisons (nettipattam) assemble at Vadakkunnathan Temple for a spectacular percussion battle between two groups.",
     "regional_variations": "Unique to Thrissur; the Panchavadyam percussion ensemble is world-renowned.",
     "rituals": ["Elephant procession", "Panchavadyam percussion", "Kudamattam (umbrella exchange)", "Vedikettu fireworks"],
     "popularity_score": 9.7, "unesco_recognized": False, "tags": ["elephants", "percussion", "temple", "fireworks"]},

    {"id": "vishu", "name": "Vishu", "state_id": "kerala",
     "month": "April", "season": "Spring", "duration_days": 1,
     "type": "New Year", "significance": "Kerala's astronomical New Year. The kani (auspicious first sight) consists of gold, rice, fruits, vegetables, flowers — viewed at dawn for a prosperous year. Children receive vishukkaineetam (money gift) from elders.",
     "regional_variations": "Similar to Bihu (Assam), Baisakhi (Punjab), Ugadi (Karnataka/AP).",
     "rituals": ["Vishu Kani arrangement at midnight", "Viewing kani at dawn", "Vishukkaineetam giving", "Fireworks"],
     "popularity_score": 8.5, "unesco_recognized": False, "tags": ["new year", "family", "auspicious"]},

    # TAMIL NADU
    {"id": "pongal", "name": "Pongal", "state_id": "tamil_nadu",
     "month": "January", "season": "Winter", "duration_days": 4,
     "type": "Harvest", "significance": "Tamil Nadu's most important harvest festival, thanking the Sun God, rain, and cattle. Sweet Pongal is cooked in clay pots outdoors; when it boils over, people shout 'Pongalo Pongal!'. Cattle are decorated and honored on Mattu Pongal.",
     "regional_variations": "Jallikattu (bull-taming sport) is unique to Madurai and Pudukkottai districts.",
     "rituals": ["Kolam drawing", "Pongal cooking outdoors", "Sugarcane offering", "Jallikattu (selective)"],
     "popularity_score": 9.4, "unesco_recognized": False, "tags": ["harvest", "sun", "cattle", "cooking"]},

    {"id": "chithirai_festival", "name": "Chithirai Festival", "state_id": "tamil_nadu",
     "month": "April-May", "season": "Summer", "duration_days": 14,
     "type": "Temple Festival", "significance": "Madurai's greatest festival celebrating the celestial wedding of Lord Sundareswara (Shiva) and Goddess Meenakshi. Grand procession through Madurai's four major streets with the deities on golden chariots.",
     "regional_variations": "Unique to Madurai; draws over a million pilgrims.",
     "rituals": ["Celestial wedding ceremony", "Ther (chariot) procession", "Kallazhagar procession to river", "Classical music"],
     "popularity_score": 9.3, "unesco_recognized": False, "tags": ["temple", "procession", "devotion", "chariot"]},

    # GUJARAT
    {"id": "navratri_garba", "name": "Navratri Garba", "state_id": "gujarat",
     "month": "September-October", "season": "Autumn", "duration_days": 9,
     "type": "Religious-Cultural", "significance": "Gujarat's Navratri is the world's longest dance festival, entered into the Guinness World Records. Millions dance Garba (circle dance) and Dandiya Raas (stick dance) through 9 nights in honour of Goddess Amba/Durga.",
     "regional_variations": "Vadodara and Ahmedabad have the most famous celebrations; traditional vs. fusion garba styles.",
     "rituals": ["Garba dance circles", "Dandiya Raas", "Garba lighting (deepak)", "Aarti to Goddess"],
     "popularity_score": 9.6, "unesco_recognized": True, "tags": ["dance", "music", "goddess", "night festival"]},

    {"id": "rann_utsav", "name": "Rann Utsav", "state_id": "gujarat",
     "month": "November-February", "season": "Winter", "duration_days": 90,
     "type": "Cultural", "significance": "India's longest festival, held on the white salt desert of Kutch under the full moon. Tented city, folk music, handicrafts, folk dances of Kutchi communities, camel rides, and cultural programmes.",
     "regional_variations": "Held in Dhordo village, Kutch. The full moon night is the highlight.",
     "rituals": ["White Rann moonlit walk", "Cultural performances", "Handicraft fair", "Tribal music"],
     "popularity_score": 9.1, "unesco_recognized": False, "tags": ["desert", "music", "craft", "moonlit", "nature"]},

    # WEST BENGAL
    {"id": "durga_puja", "name": "Durga Puja", "state_id": "west_bengal",
     "month": "September-October", "season": "Autumn", "duration_days": 5,
     "type": "Religious-Cultural", "significance": "Bengal's greatest festival and cultural extravaganza. Thousands of elaborately decorated pandals (temporary structures) house magnificent clay idols of Goddess Durga. The entire city transforms into an open-air art gallery.",
     "regional_variations": "Kolkata's North vs South Kolkata pandals are famous; Bishorjon (immersion) on Bijoya Dashami is cathartic.",
     "rituals": ["Mahalaya dawn chant", "Puja rituals over 4 days", "Dhunuchi dance", "Sindoor Khela", "Bishorjon immersion"],
     "popularity_score": 9.9, "unesco_recognized": True, "tags": ["goddess", "art", "pandal", "community", "immersion"]},

    {"id": "poila_boishakh", "name": "Poila Boishakh", "state_id": "west_bengal",
     "month": "April", "season": "Spring", "duration_days": 1,
     "type": "New Year", "significance": "Bengali New Year, celebrated with Tagore songs at dawn, new clothes, mishti (sweets), and the Prabhat Pheri (morning procession). Every Bengali shop opens a new ledger — Hal Khata.",
     "regional_variations": "Celebrated identically in Bangladesh; Dhaka's Mangal Shobhajatra procession is UNESCO-recognized.",
     "rituals": ["Prabhat Pheri dawn procession", "Tagore songs", "Hal Khata opening", "Ilish maach (hilsa fish) feast"],
     "popularity_score": 8.8, "unesco_recognized": False, "tags": ["new year", "music", "sweets", "dawn"]},

    # UTTAR PRADESH
    {"id": "kumbh_mela", "name": "Kumbh Mela", "state_id": "uttar_pradesh",
     "month": "January-March", "season": "Winter", "duration_days": 55,
     "type": "Religious", "significance": "The world's largest peaceful human gathering — over 400 million attended Prayagraj's 2019 Kumbh. Held at the Sangam (confluence of Ganga, Yamuna, Saraswati). Bathing on auspicious dates (Shahi Snan) believed to cleanse all sins.",
     "regional_variations": "Kumbh rotates between Prayagraj, Haridwar, Ujjain, Nashik every 3 years. Ardh Kumbh every 6 years.",
     "rituals": ["Shahi Snan (royal bath)", "Sadhu processions", "Akhara camps", "Spiritual discourses"],
     "popularity_score": 10.0, "unesco_recognized": True, "tags": ["pilgrimage", "holy bath", "sadhus", "river", "massive"]},

    {"id": "dev_deepawali", "name": "Dev Deepawali", "state_id": "uttar_pradesh",
     "month": "November", "season": "Autumn", "duration_days": 1,
     "type": "Religious", "significance": "Held 15 days after Diwali on Kartik Purnima, when gods descend to earth and the 84 ghats of Varanasi are illuminated with millions of diyas (oil lamps). The Ganga glows orange in the most breathtaking visual in India.",
     "regional_variations": "Varanasi-specific. Now celebrated in other towns along the Ganga.",
     "rituals": ["Lighting 1 million diyas on ghats", "Ganga Aarti", "Boat rides", "Fireworks"],
     "popularity_score": 9.5, "unesco_recognized": False, "tags": ["diyas", "ghats", "river", "lights", "night"]},

    # PUNJAB
    {"id": "baisakhi", "name": "Baisakhi", "state_id": "punjab",
     "month": "April", "season": "Spring", "duration_days": 1,
     "type": "Harvest-Religious", "significance": "Punjab's most important festival — marks the Sikh New Year and the founding of the Khalsa Panth by Guru Gobind Singh in 1699. Bhangra and Giddha dances, new crops, Golden Temple celebrations.",
     "regional_variations": "Golden Temple in Amritsar is the epicentre; rural Punjab celebrates with folk dances in fields.",
     "rituals": ["Golden Temple visit", "Bhangra and Giddha dance", "Nagar Kirtan procession", "Parsad distribution"],
     "popularity_score": 9.3, "unesco_recognized": False, "tags": ["harvest", "sikh", "dance", "new year", "community"]},

    # ASSAM
    {"id": "bihu", "name": "Bihu (Rongali)", "state_id": "assam",
     "month": "April", "season": "Spring", "duration_days": 7,
     "type": "Harvest-Cultural", "significance": "Assam's identity festival, marking the Assamese New Year and spring harvest. Rongali Bihu features Bihu dance (energetic hip-shaking dance), Husori (house-to-house singing), and the exchange of Gamosa (white cloth with red border).",
     "regional_variations": "Three Bihus exist: Rongali (spring), Kongali (autumn), Bhogali (winter harvest feast).",
     "rituals": ["Bihu dance", "Husori singing", "Gamosa gifting", "Sattriya music", "Community feasting"],
     "popularity_score": 9.0, "unesco_recognized": False, "tags": ["harvest", "dance", "music", "new year", "community"]},

    # KARNATAKA
    {"id": "mysore_dasara", "name": "Mysore Dasara", "state_id": "karnataka",
     "month": "September-October", "season": "Autumn", "duration_days": 10,
     "type": "Cultural-Royal", "significance": "One of India's most magnificent festivals — the Mysore Palace is illuminated by 100,000 bulbs. On Vijayadashami, a golden howdah (palanquin) carrying Goddess Chamundeshwari is carried by a decorated elephant through the streets.",
     "regional_variations": "Mysore-centric; the royal family of Wadiyars still plays a ceremonial role.",
     "rituals": ["Palace illumination", "Golden howdah procession", "Wadiyar puja ceremony", "Cultural programmes", "Torch parade"],
     "popularity_score": 9.7, "unesco_recognized": False, "tags": ["royal", "elephants", "lights", "procession", "palace"]},

    # ODISHA
    {"id": "rath_yatra", "name": "Puri Rath Yatra", "state_id": "odisha",
     "month": "June-July", "season": "Monsoon", "duration_days": 9,
     "type": "Religious", "significance": "The world's grandest chariot festival — three massive wooden chariots (raths) carrying Lord Jagannath, Balabhadra, and Subhadra are pulled by thousands of devotees through Puri's Grand Road. The word 'Juggernaut' comes from this.",
     "regional_variations": "Main festival at Puri; smaller versions held across Odisha and globally wherever Jagannath temples exist.",
     "rituals": ["Chariot construction from sacred trees", "Chhera Pahanra (king sweeps chariot)", "Gundicha Yatra", "Return journey (Bahuda Yatra)"],
     "popularity_score": 9.8, "unesco_recognized": False, "tags": ["chariots", "devotion", "procession", "massive", "coastal"]},

    # TELANGANA
    {"id": "bathukamma", "name": "Bathukamma", "state_id": "telangana",
     "month": "September-October", "season": "Autumn", "duration_days": 9,
     "type": "Women's Festival", "significance": "Telangana's floral festival of feminine beauty. Women stack wildflowers (primarily Tangedu and Gunugu) into conical towers, dance around them in circles singing Bathukamma songs, then immerse them in lakes.",
     "regional_variations": "Unique to Telangana; the final Saddula Bathukamma on Durgashtami is the grandest.",
     "rituals": ["Flower stack arrangement", "Circular dance singing Bathukamma songs", "Flower immersion", "Women's games"],
     "popularity_score": 8.9, "unesco_recognized": False, "tags": ["flowers", "women", "dance", "song", "nature"]},

    # NAGALAND
    {"id": "hornbill_festival", "name": "Hornbill Festival", "state_id": "nagaland",
     "month": "December", "season": "Winter", "duration_days": 10,
     "type": "Cultural", "significance": "The Festival of Festivals — all 16 Naga tribes gather in warrior regalia to showcase their songs, dances, food, and traditions. Named after the Great Hornbill, revered across Naga tribes. Held at Kisama Heritage Village.",
     "regional_variations": "Unique to Nagaland; held at Kisama near Kohima.",
     "rituals": ["Naga war dance", "Log drum festival", "Traditional wrestling", "Indigenous fire-making", "Morungs (traditional youth dormitory) display"],
     "popularity_score": 9.4, "unesco_recognized": False, "tags": ["tribal", "warrior", "dance", "music", "craft", "unique"]},

    # MADHYA PRADESH
    {"id": "khajuraho_dance", "name": "Khajuraho Dance Festival", "state_id": "madhya_pradesh",
     "month": "February", "season": "Winter", "duration_days": 7,
     "type": "Classical Arts", "significance": "Classical dance forms — Bharatanatyam, Kathak, Odissi, Manipuri, Kuchipudi, Mohiniattam — performed against the backdrop of the 10th-century Khajuraho temples under the stars. One of India's most prestigious dance festivals.",
     "regional_variations": "Unique to Khajuraho; the temples themselves are the backdrop.",
     "rituals": ["Sunrise and evening classical dance recitals", "Temple visit", "Craft bazaar"],
     "popularity_score": 9.2, "unesco_recognized": False, "tags": ["classical dance", "temples", "arts", "night", "heritage"]},
]

# ─────────────────────────────────────────────
# FOODS DATA
# ─────────────────────────────────────────────

FOODS_DATA = [
    # MAHARASHTRA
    {"id": "vada_pav", "name": "Vada Pav", "state_id": "maharashtra",
     "type": "Street Food", "category": "Snack",
     "is_vegetarian": True, "is_vegan": True,
     "spice_level": "Medium", "price_range": "₹15–40",
     "description": "Mumbai's beloved soul food — a spicy potato fritter (vada) sandwiched in a soft bun (pav) with dry garlic chutney, green chutney, and fried chilli. Called 'Mumbai's burger', it feeds the city's millions.",
     "ingredients": ["Potato", "Gram flour", "Pav bun", "Garlic chutney", "Green chutney", "Turmeric", "Mustard seeds"],
     "best_places": ["Ashok Vada Pav (Dadar)", "Shivaji Park stalls", "Any platform stall on Mumbai local"],
     "meal_time": ["Breakfast", "Snack"],
     "nutritional_note": "High carb, moderate protein. Filling and energy-dense.",
     "tags": ["iconic", "street food", "quick", "budget", "vegetarian"],
     "popularity_score": 9.5},

    {"id": "misal_pav", "name": "Misal Pav", "state_id": "maharashtra",
     "type": "Main Course", "category": "Breakfast/Lunch",
     "is_vegetarian": True, "is_vegan": False,
     "spice_level": "Very Spicy", "price_range": "₹60–150",
     "description": "A fiery, tangy curry of sprouted moth beans topped with crunchy farsan (mixture), onion, lemon, and served with buttered pav. Pune's version (Puneri misal) is famously the spiciest in the world.",
     "ingredients": ["Moth beans sprouts", "Onions", "Tomatoes", "Farsan", "Kokum", "Spices", "Pav"],
     "best_places": ["Bedekar Misal (Pune)", "Mamledar Misal (Thane)", "Katakirr Misal (Kolhapur)"],
     "meal_time": ["Breakfast", "Lunch"],
     "nutritional_note": "High protein from sprouted beans, good fibre content.",
     "tags": ["spicy", "legendary", "protein-rich", "vegetarian"],
     "popularity_score": 9.2},

    {"id": "puran_poli", "name": "Puran Poli", "state_id": "maharashtra",
     "type": "Festive Food", "category": "Bread/Sweet",
     "is_vegetarian": True, "is_vegan": False,
     "spice_level": "Mild", "price_range": "₹40–120",
     "description": "A sweet flatbread stuffed with a filling of cooked chana dal, jaggery, and cardamom. Central to Holi, Gudi Padwa, and major festivals. Best eaten warm, drenched in ghee. Each family has a slightly different recipe.",
     "ingredients": ["Wheat flour", "Chana dal", "Jaggery", "Cardamom", "Saffron", "Ghee"],
     "best_places": ["Chitale Bandhu (Pune)", "Home-cooked during festivals", "Maheshwar restaurant chain"],
     "meal_time": ["Lunch", "Festive"],
     "nutritional_note": "High in carbs and natural sugars from jaggery; moderate protein from dal.",
     "tags": ["festive", "sweet", "traditional", "comfort food"],
     "popularity_score": 8.8},

    {"id": "kolhapuri_chicken", "name": "Kolhapuri Chicken", "state_id": "maharashtra",
     "type": "Main Course", "category": "Curry",
     "is_vegetarian": False, "is_vegan": False,
     "spice_level": "Extremely Spicy", "price_range": "₹180–350",
     "description": "One of India's most intensely spiced dishes — a dry, fiery chicken preparation using the unique Kolhapuri masala with 15+ spices including stone flower, star anise, and dried coconut. A rite of passage for spice lovers.",
     "ingredients": ["Chicken", "Kolhapuri masala", "Dried coconut", "Stone flower", "Star anise", "Sesame seeds"],
     "best_places": ["Padma Guest House (Kolhapur)", "Hotel Sudama (Kolhapur)", "Madrasi Hotel (Kolhapur)"],
     "meal_time": ["Lunch", "Dinner"],
     "nutritional_note": "High protein, rich in spices with anti-inflammatory properties.",
     "tags": ["extremely spicy", "non-veg", "legendary", "Kolhapur"],
     "popularity_score": 9.0},

    # RAJASTHAN
    {"id": "dal_baati_churma", "name": "Dal Baati Churma", "state_id": "rajasthan",
     "type": "Main Course", "category": "Meal",
     "is_vegetarian": True, "is_vegan": False,
     "spice_level": "Mild-Medium", "price_range": "₹120–250",
     "description": "Rajasthan's iconic three-in-one meal: hard wheat balls (baati) baked in a wood fire, served with five-lentil dal and sweet, crumbled churma (coarsely ground wheat with ghee and jaggery). Originated with Rajput warriors who baked baati in hot sand.",
     "ingredients": ["Wheat flour", "Panch dal (5 lentils)", "Jaggery", "Ghee", "Spices"],
     "best_places": ["Chokhi Dhani (Jaipur)", "LMB Restaurant (Jaipur)", "Rawat Kachori (Jaipur)"],
     "meal_time": ["Lunch", "Dinner"],
     "nutritional_note": "High energy meal, rich in protein (lentils) and carbs. The ghee content is traditionally high.",
     "tags": ["iconic", "warrior food", "vegetarian", "ghee", "hearty"],
     "popularity_score": 9.6},

    {"id": "laal_maas", "name": "Laal Maas", "state_id": "rajasthan",
     "type": "Main Course", "category": "Curry",
     "is_vegetarian": False, "is_vegan": False,
     "spice_level": "Very Spicy", "price_range": "₹300–600",
     "description": "The crown jewel of Rajasthani meat cooking — a brilliant red mutton curry made with Mathania red chillies (distinct from regular chilli, they give colour without excessive heat) and whole spices. Originally a royal hunting dish.",
     "ingredients": ["Mutton", "Mathania red chillies", "Yogurt", "Garlic", "Whole spices", "Mustard oil"],
     "best_places": ["Handi Restaurant (Jaipur)", "Niros (Jaipur)", "Ambrai (Udaipur)"],
     "meal_time": ["Lunch", "Dinner"],
     "nutritional_note": "High protein, rich in iron from mutton. Chillies provide antioxidants.",
     "tags": ["royal", "fiery", "mutton", "legendary", "non-veg"],
     "popularity_score": 9.4},

    {"id": "pyaaz_kachori", "name": "Pyaaz Kachori", "state_id": "rajasthan",
     "type": "Street Food", "category": "Snack",
     "is_vegetarian": True, "is_vegan": True,
     "spice_level": "Medium", "price_range": "₹20–50",
     "description": "Jodhpur's most loved street food — a flaky, deep-fried pastry filled with a spiced onion and fennel mixture. Crispy outside, flavourful inside, eaten with tamarind chutney and green chutney. Best at sunrise outside the clock tower.",
     "ingredients": ["Wheat flour", "Onion", "Fennel seeds", "Coriander", "Kachori masala"],
     "best_places": ["Janta Sweet Home (Jodhpur)", "Mishrilal (Jodhpur)", "Any Jodhpur bazaar shop"],
     "meal_time": ["Breakfast", "Snack"],
     "nutritional_note": "Deep fried, high in carbs. Best as an occasional indulgence.",
     "tags": ["street food", "flaky", "breakfast", "vegetarian", "budget"],
     "popularity_score": 8.9},

    # KERALA
    {"id": "kerala_sadhya", "name": "Kerala Sadhya", "state_id": "kerala",
     "type": "Festive Meal", "category": "Thali",
     "is_vegetarian": True, "is_vegan": True,
     "spice_level": "Mild-Medium", "price_range": "₹150–400",
     "description": "The ultimate vegetarian feast — 26+ dishes served on a fresh banana leaf in strict prescribed positions. Includes sambar, 4 types of curry, payasam, pickle, pappadam, banana, and rice. The Onam Sadhya is a UNESCO-recognized cultural tradition.",
     "ingredients": ["Rice", "Sambar", "Avial", "Thoran", "Olan", "Rasam", "Payasam", "Pappadam", "Pickle"],
     "best_places": ["Any sadya-serving Kerala restaurant during Onam", "Paragon (Kozhikode)", "Cheraman Beach Resort"],
     "meal_time": ["Lunch", "Festive"],
     "nutritional_note": "Nutritionally complete meal — covers all macro and micronutrients in balanced portions.",
     "tags": ["feast", "banana leaf", "festive", "vegetarian", "balanced", "Onam"],
     "popularity_score": 9.8},

    {"id": "fish_molee", "name": "Fish Molee", "state_id": "kerala",
     "type": "Main Course", "category": "Curry",
     "is_vegetarian": False, "is_vegan": False,
     "spice_level": "Mild", "price_range": "₹200–450",
     "description": "A delicate, golden-hued fish stew cooked in coconut milk with turmeric, ginger, and green chillies. No red chilli, no grinding — the dish relies entirely on the natural sweetness of fresh fish and coconut. Signature Keralan Christian cuisine.",
     "regional_name": "Molee / Moli",
     "ingredients": ["Pearl spot fish (Karimeen)", "Coconut milk", "Turmeric", "Ginger", "Green chilli", "Tomato"],
     "best_places": ["Malabar Junction (Thiruvananthapuram)", "Casino Hotel (Kochi)", "Any local Syrian Christian home"],
     "meal_time": ["Lunch", "Dinner"],
     "nutritional_note": "High protein, rich in omega-3 fatty acids. Coconut milk adds healthy fats.",
     "tags": ["coconut", "mild", "fish", "Keralan Christian", "coastal"],
     "popularity_score": 9.1},

    {"id": "puttu_kadala", "name": "Puttu & Kadala Curry", "state_id": "kerala",
     "type": "Breakfast", "category": "Main",
     "is_vegetarian": True, "is_vegan": True,
     "spice_level": "Medium", "price_range": "₹60–120",
     "description": "Kerala's beloved breakfast — steamed rice flour cylinders (puttu) with grated coconut layers, served with spicy black chickpea curry (kadala). The contrast of the bland, soft puttu and fiery kadala is the genius of this dish.",
     "ingredients": ["Rice flour", "Coconut (grated)", "Black chickpeas", "Shallots", "Mustard seeds", "Curry leaves"],
     "best_places": ["Any Kerala 'hotel' (local eatery) at 7am", "Saravana Bhavan (Chennai)", "Home-cooked"],
     "meal_time": ["Breakfast"],
     "nutritional_note": "Gluten-free, high-fibre, good protein from black chickpeas.",
     "tags": ["breakfast", "gluten-free", "protein", "traditional", "quick"],
     "popularity_score": 9.3},

    # TAMIL NADU
    {"id": "chettinad_chicken", "name": "Chettinad Chicken Curry", "state_id": "tamil_nadu",
     "type": "Main Course", "category": "Curry",
     "is_vegetarian": False, "is_vegan": False,
     "spice_level": "Very Spicy", "price_range": "₹200–500",
     "description": "The most complex regional chicken dish in India — 25+ freshly ground spices including kalpasi (stone flower), marathi mokku (dried flower pods), and gundu chilli. Each Chettiar family guards their masala recipe. Eaten with idiyappam or parotta.",
     "ingredients": ["Chicken", "Kalpasi", "Marathi mokku", "Gundu chilli", "Fresh coconut", "Sesame seeds", "25+ whole spices"],
     "best_places": ["The Bangala (Karaikudi)", "Anjappar (Chennai)", "Hotels in Karaikudi town"],
     "meal_time": ["Lunch", "Dinner"],
     "nutritional_note": "High protein, extremely high in antioxidants from unique spices.",
     "tags": ["complex", "spicy", "non-veg", "Chettinad", "aromatic", "25-spice"],
     "popularity_score": 9.5},

    {"id": "idli_sambar", "name": "Idli Sambar", "state_id": "tamil_nadu",
     "type": "Breakfast", "category": "Main",
     "is_vegetarian": True, "is_vegan": True,
     "spice_level": "Mild", "price_range": "₹40–100",
     "description": "The quintessential South Indian breakfast — soft steamed rice-lentil cakes (idli) served with lentil-vegetable stew (sambar) and coconut chutney. Simple, nutritious, and eaten by millions daily. Idli was rated one of the world's healthiest foods by WHO.",
     "ingredients": ["Idli rice", "Urad dal", "Toor dal", "Vegetables", "Tamarind", "Coconut"],
     "best_places": ["Murugan Idli Shop (Chennai)", "Saravana Bhavan (global)", "Ratna Cafe (Chennai)"],
     "meal_time": ["Breakfast"],
     "nutritional_note": "Fermented (probiotic-rich), high protein, low fat, gluten-free. Extremely healthy.",
     "tags": ["healthy", "breakfast", "fermented", "probiotic", "global", "vegetarian"],
     "popularity_score": 9.7},

    {"id": "dosa", "name": "Masala Dosa", "state_id": "tamil_nadu",
     "type": "Breakfast/Snack", "category": "Crepe",
     "is_vegetarian": True, "is_vegan": True,
     "spice_level": "Mild-Medium", "price_range": "₹50–150",
     "description": "A large, crispy, golden rice-and-lentil crepe filled with spiced potato masala. One of South India's greatest culinary exports. Karnataka claims the original paper dosa; Tamil Nadu has its own beloved crispy version.",
     "ingredients": ["Idli rice", "Urad dal", "Potato", "Onion", "Mustard seeds", "Curry leaves", "Turmeric"],
     "best_places": ["Woodlands Hotel (Chennai)", "Vidyarthi Bhavan (Bengaluru)", "Any South Indian tiffin centre"],
     "meal_time": ["Breakfast", "Snack"],
     "nutritional_note": "Fermented batter adds probiotics. The potato filling adds potassium and starch.",
     "tags": ["iconic", "crispy", "breakfast", "vegetarian", "gluten-free"],
     "popularity_score": 9.8},

    # GUJARAT
    {"id": "dhokla", "name": "Khaman Dhokla", "state_id": "gujarat",
     "type": "Snack/Breakfast", "category": "Steamed Snack",
     "is_vegetarian": True, "is_vegan": True,
     "spice_level": "Mild", "price_range": "₹30–80",
     "description": "Gujarat's most beloved snack — a soft, spongy, slightly sour steamed cake made from fermented chickpea flour, tempered with mustard seeds, curry leaves, and green chilli, topped with fresh coriander and coconut. Light, addictive, and nutritious.",
     "ingredients": ["Besan (chickpea flour)", "Semolina", "Yogurt", "Eno/baking soda", "Mustard seeds", "Curry leaves"],
     "best_places": ["Mehta ni Dhokla (Ahmedabad)", "Agashiye (Ahmedabad)", "Any Gujarati snack shop"],
     "meal_time": ["Breakfast", "Snack"],
     "nutritional_note": "High protein from chickpeas. Steamed, not fried — very low fat.",
     "tags": ["light", "healthy", "steamed", "snack", "fermented"],
     "popularity_score": 9.0},

    {"id": "thepla", "name": "Thepla", "state_id": "gujarat",
     "type": "Bread", "category": "Flatbread",
     "is_vegetarian": True, "is_vegan": True,
     "spice_level": "Mild-Medium", "price_range": "₹20–60",
     "description": "Gujarat's travel bread — a thin, spiced flatbread made with whole wheat flour, fenugreek leaves (methi), and yogurt. It stays fresh for 4-5 days, making it the perfect train travel food. Served with aam ras (mango pulp) or pickled green chilli.",
     "ingredients": ["Whole wheat flour", "Fresh fenugreek (methi)", "Yogurt", "Turmeric", "Chilli powder"],
     "best_places": ["Any Gujarati home (the real deal)", "Agashiye (Ahmedabad)", "Gordhan Thal (Ahmedabad)"],
     "meal_time": ["Breakfast", "Snack", "Travel food"],
     "nutritional_note": "Fenugreek adds iron and fibre. Low glycaemic flatbread.",
     "tags": ["travel food", "fenugreek", "healthy", "flatbread", "gujarati"],
     "popularity_score": 8.6},

    # WEST BENGAL
    {"id": "hilsa_mustard", "name": "Shorshe Ilish (Hilsa in Mustard)", "state_id": "west_bengal",
     "type": "Main Course", "category": "Fish Curry",
     "is_vegetarian": False, "is_vegan": False,
     "spice_level": "Medium", "price_range": "₹400–900",
     "description": "Bengali cuisine's crown jewel — hilsa (ilish) fish steamed or shallow-fried in a pungent mustard paste with green chilli and nigella seeds. The hilsa's rich, fatty flesh and the sharp mustard create an unforgettable contrast. Bengalis consider hilsa season (June-September) a cultural event.",
     "ingredients": ["Hilsa fish (Ilish)", "Mustard paste", "Mustard oil", "Green chilli", "Nigella seeds", "Turmeric"],
     "best_places": ["6 Ballygunge Place (Kolkata)", "Bhojohori Manna (Kolkata)", "Any Bengali home during monsoon"],
     "meal_time": ["Lunch"],
     "nutritional_note": "Hilsa is extremely rich in omega-3. Mustard oil adds monounsaturated fats.",
     "tags": ["iconic", "monsoon", "Bengali", "fish", "mustard", "cultural"],
     "popularity_score": 9.6},

    {"id": "mishti_doi", "name": "Mishti Doi", "state_id": "west_bengal",
     "type": "Dessert", "category": "Sweet",
     "is_vegetarian": True, "is_vegan": False,
     "spice_level": "None", "price_range": "₹30–80",
     "description": "Bengali sweet yogurt set in clay pots — caramelised milk and sugar slow-cooked and fermented overnight. The earthen clay absorbs excess moisture, giving a creamy, dense texture unlike any other yogurt. A Bengali meal is incomplete without it.",
     "ingredients": ["Full fat milk", "Date jaggery (nolen gur)", "Yogurt culture"],
     "best_places": ["Ganguram (Kolkata)", "Balaram Mullick (Kolkata)", "KC Das (Kolkata)"],
     "meal_time": ["Dessert", "Festive"],
     "nutritional_note": "High in calcium, probiotics, and natural sugars from jaggery.",
     "tags": ["dessert", "clay pot", "sweet", "fermented", "Bengali"],
     "popularity_score": 9.3},

    # UTTAR PRADESH
    {"id": "lucknowi_biryani", "name": "Lucknowi Biryani (Dum Pukht)", "state_id": "uttar_pradesh",
     "type": "Main Course", "category": "Rice",
     "is_vegetarian": False, "is_vegan": False,
     "spice_level": "Mild-Medium", "price_range": "₹250–600",
     "description": "The gentlest of all Indian biryanis — the dum pukht (slow-sealed cooking) technique involves sealing the vessel with dough and slow-cooking on a low flame. Lucknawi biryani is known for its delicate saffron aroma, subtle whole spices, and the meat falling off the bone.",
     "ingredients": ["Basmati rice", "Mutton/chicken", "Saffron", "Fried onions", "Whole spices", "Rose water"],
     "best_places": ["Wahid Biryani (Lucknow)", "Dastarkhwan (Lucknow)", "Royal Cafe (Lucknow)"],
     "meal_time": ["Lunch", "Dinner"],
     "nutritional_note": "Protein-rich from meat; basmati rice provides low-GI carbs.",
     "tags": ["dum pukht", "royal", "aromatic", "non-veg", "Nawabi", "gentle"],
     "popularity_score": 9.5},

    {"id": "tunday_kebab", "name": "Tunday Kebab", "state_id": "uttar_pradesh",
     "type": "Starter", "category": "Kebab",
     "is_vegetarian": False, "is_vegan": False,
     "spice_level": "Mild", "price_range": "₹150–300",
     "description": "The most famous kebab in India — melt-in-the-mouth buffalo meat kebab with a secret spice mix of 160 spices, created for the toothless Nawab of Awadh. Cooked on an iron griddle (tawa) with minimal fat. Tunday's original shop has been making it since 1905.",
     "ingredients": ["Buffalo meat (keema)", "Green papaya (tenderiser)", "160+ spice mix", "Ghee", "Egg"],
     "best_places": ["Tunday Kababi (Chowk, Lucknow)", "Wahid (Lucknow)", "Dastarkhwan (Lucknow)"],
     "meal_time": ["Snack", "Dinner"],
     "nutritional_note": "High protein, moderate fat. Green papaya acts as natural tenderiser.",
     "tags": ["Nawabi", "melt-in-mouth", "160 spices", "legendary", "kebab"],
     "popularity_score": 9.7},

    # PUNJAB
    {"id": "butter_chicken", "name": "Murgh Makhani (Butter Chicken)", "state_id": "punjab",
     "type": "Main Course", "category": "Curry",
     "is_vegetarian": False, "is_vegan": False,
     "spice_level": "Mild-Medium", "price_range": "₹200–400",
     "description": "The most ordered Indian dish globally — invented by accident in 1947 at Moti Mahal, New Delhi by Kundan Lal Gujral. Tender tandoor-roasted chicken in a rich, creamy tomato-butter gravy with fenugreek leaves (kasuri methi). The dish that introduced India to the world.",
     "ingredients": ["Chicken", "Butter", "Cream", "Tomato", "Kasuri methi", "Spices", "Cream"],
     "best_places": ["Moti Mahal (Delhi/Daryaganj)", "Gulati (Delhi)", "Bukhara (Delhi)"],
     "meal_time": ["Lunch", "Dinner"],
     "nutritional_note": "High protein, high fat from butter and cream. Tomato base adds lycopene.",
     "tags": ["global icon", "creamy", "mild", "non-veg", "widely loved"],
     "popularity_score": 9.9},

    {"id": "amritsari_kulcha", "name": "Amritsari Kulcha", "state_id": "punjab",
     "type": "Bread", "category": "Bread Meal",
     "is_vegetarian": True, "is_vegan": False,
     "spice_level": "Medium", "price_range": "₹60–150",
     "description": "Amritsar's gift to the world — flaky, stuffed leavened bread cooked in a tandoor or on an iron plate, stuffed with spiced potato or paneer, slathered in butter, served with tangy chole (chickpea curry) and sliced onion. Eaten at the legendary Kesar da Dhaba.",
     "ingredients": ["Refined flour", "Potato/Paneer filling", "Butter", "Spices", "Chole"],
     "best_places": ["Kesar Da Dhaba (Amritsar)", "Bharawan Da Dhaba (Amritsar)", "any street stall near Golden Temple"],
     "meal_time": ["Breakfast", "Lunch"],
     "nutritional_note": "High carbs, moderate protein from paneer/chole, high butter content.",
     "tags": ["stuffed", "tandoor", "butter", "Amritsar", "pilgrimage food"],
     "popularity_score": 9.4},

    # TELANGANA
    {"id": "hyderabadi_biryani", "name": "Hyderabadi Biryani", "state_id": "telangana",
     "type": "Main Course", "category": "Rice",
     "is_vegetarian": False, "is_vegan": False,
     "spice_level": "Spicy", "price_range": "₹180–450",
     "description": "India's most ordered dish on food delivery apps — Hyderabadi biryani is a dum-cooked rice dish with marinated meat, fried onions (birista), saffron, and whole spices. Pakki (pre-cooked) and kacchi (raw marinated meat) styles both exist. Paradise Biryani has served over 100 million plates.",
     "ingredients": ["Basmati rice", "Mutton/Chicken", "Fried onions", "Saffron", "Yogurt", "Whole spices", "Ghee"],
     "best_places": ["Paradise Biryani (Hyderabad)", "Bawarchi (Hyderabad)", "Café Bahar (Hyderabad)"],
     "meal_time": ["Lunch", "Dinner"],
     "nutritional_note": "High protein, high carb. Ghee adds saturated fat. Fermented yogurt helps digestion.",
     "tags": ["iconic", "Hyderabadi", "dum", "non-veg", "national favourite"],
     "popularity_score": 9.9},

    # KARNATAKA
    {"id": "bisi_bele_bath", "name": "Bisi Bele Bath", "state_id": "karnataka",
     "type": "Main Course", "category": "Rice Dish",
     "is_vegetarian": True, "is_vegan": True,
     "spice_level": "Medium", "price_range": "₹80–180",
     "description": "Karnataka's quintessential comfort food — a piping hot one-pot dish of rice, toor dal, vegetables, and a special Bisi Bele Bath powder with cinnamon, cloves, and coconut. Served with raita and pappadam. The name means 'hot lentil rice'.",
     "ingredients": ["Rice", "Toor dal", "Mixed vegetables", "Tamarind", "Bisi Bele Bath masala", "Ghee"],
     "best_places": ["Hotel Janatha (Bengaluru)", "MTR (Bengaluru)", "Any Udupi restaurant"],
     "meal_time": ["Lunch"],
     "nutritional_note": "Complete protein (rice + lentils), high fibre, nutritionally balanced.",
     "tags": ["comfort food", "one-pot", "vegetarian", "Karnataka", "aromatic"],
     "popularity_score": 9.2},

    # ASSAM
    {"id": "duck_banana_flower", "name": "Duck with Banana Flower (Kol Phulor Mankho)", "state_id": "assam",
     "type": "Main Course", "category": "Curry",
     "is_vegetarian": False, "is_vegan": False,
     "spice_level": "Medium", "price_range": "₹250–500",
     "description": "Assam's most distinctive dish — duck meat slow-cooked with banana flower (kol phul), ash gourd, and spices. A uniquely Assamese combination that's earthy, aromatic, and rich. Central to Assamese feasting and Bihu celebrations.",
     "ingredients": ["Duck", "Banana flower", "Ash gourd", "Ginger", "Garlic", "Mustard oil"],
     "best_places": ["Paradise (Guwahati)", "Any Assamese home during Bihu", "Jonaki Bihu restaurant"],
     "meal_time": ["Lunch", "Dinner"],
     "nutritional_note": "Banana flower is high in fibre and iron; duck provides richer fat profile than chicken.",
     "tags": ["unique", "Assamese", "festive", "non-veg", "earthy"],
     "popularity_score": 8.4},

    # ODISHA
    {"id": "dalma", "name": "Dalma", "state_id": "odisha",
     "type": "Main Course", "category": "Dal Dish",
     "is_vegetarian": True, "is_vegan": True,
     "spice_level": "Mild", "price_range": "₹60–120",
     "description": "The soul of Odisha — toor dal cooked with seasonal vegetables (raw papaya, banana, sweet potato), tempered with dried red chilli and panch phoron (5-spice mix). Offered as prasad (sacred food) to Lord Jagannath at Puri temple. Simple, nourishing, divine.",
     "ingredients": ["Toor dal", "Raw papaya", "Banana", "Sweet potato", "Panch phoron", "Dried red chilli", "Coconut"],
     "best_places": ["Puri temple prasad", "Dalma restaurant chain (Odisha)", "Swosti Premium (Bhubaneswar)"],
     "meal_time": ["Lunch"],
     "nutritional_note": "High protein, high fibre, diverse micronutrients from multiple vegetables.",
     "tags": ["temple food", "vegetarian", "prasad", "earthy", "healthy"],
     "popularity_score": 8.7},

    # MADHYA PRADESH
    {"id": "poha_jalebi", "name": "Indori Poha with Jalebi", "state_id": "madhya_pradesh",
     "type": "Breakfast", "category": "Breakfast Combo",
     "is_vegetarian": True, "is_vegan": False,
     "spice_level": "Mild", "price_range": "₹30–70",
     "description": "Indore's morning ritual — flattened rice (poha) with fennel seeds, mustard, curry leaves, fried onion, topped with sev and pomegranate seeds, served with a crispy orange jalebi dipped in warm milk. The sweet-savoury combo is uniquely Indori.",
     "ingredients": ["Flattened rice (poha)", "Fennel seeds", "Onion", "Sev", "Pomegranate", "Jalebi", "Milk"],
     "best_places": ["Chappan Dukan area (Indore)", "Vijay Chaat (Indore)", "Any morning stall in Indore"],
     "meal_time": ["Breakfast"],
     "nutritional_note": "Light, easily digestible breakfast. Pomegranate adds antioxidants.",
     "tags": ["Indore", "breakfast", "sweet-savoury", "street food", "ritual"],
     "popularity_score": 9.1},

    # NAGALAND
    {"id": "smoked_pork_axone", "name": "Smoked Pork with Axone", "state_id": "nagaland",
     "type": "Main Course", "category": "Pork Dish",
     "is_vegetarian": False, "is_vegan": False,
     "spice_level": "Very Spicy", "price_range": "₹200–400",
     "description": "Nagaland's iconic dish — smoked pork slow-cooked with axone (fermented soybean paste) and the world's hottest chilli, the Bhut Jolokia (Ghost Pepper). The axone gives an intense umami depth unlike anything else. An acquired taste with fanatical devotees.",
     "ingredients": ["Smoked pork", "Axone (fermented soybean)", "Bhut Jolokia (ghost pepper)", "Ginger", "Bamboo shoots"],
     "best_places": ["Dzükou Tribal Kitchen (Kohima)", "Blue Poppy (Kohima)", "Any Naga home during Hornbill Festival"],
     "meal_time": ["Lunch", "Dinner"],
     "nutritional_note": "High protein, very high capsaicin (metabolism booster). Fermented axone adds probiotics.",
     "tags": ["smoked", "fermented", "ghost pepper", "tribal", "extreme", "unique"],
     "popularity_score": 8.5},
]


def build_festivals_dataset(output_path):
    dataset = {
        "meta": {"version": "1.0", "total": len(FESTIVALS_DATA),
                 "description": "Festivals dataset for BharatVerse"},
        "festivals": FESTIVALS_DATA
    }
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(dataset, f, indent=2, ensure_ascii=False)

    states_covered = len(set(f["state_id"] for f in FESTIVALS_DATA))
    print(f"✅  Festivals dataset: {len(FESTIVALS_DATA)} festivals across {states_covered} states → {output_path}")
    return dataset


def build_foods_dataset(output_path):
    dataset = {
        "meta": {"version": "1.0", "total": len(FOODS_DATA),
                 "description": "Foods dataset for BharatVerse"},
        "foods": FOODS_DATA
    }
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(dataset, f, indent=2, ensure_ascii=False)

    veg_count = sum(1 for f in FOODS_DATA if f["is_vegetarian"])
    states_covered = len(set(f["state_id"] for f in FOODS_DATA))
    print(f"✅  Foods dataset: {len(FOODS_DATA)} dishes across {states_covered} states → {output_path}")
    print(f"   Vegetarian: {veg_count} | Non-vegetarian: {len(FOODS_DATA)-veg_count}")
    return dataset


if __name__ == "__main__":
    build_festivals_dataset("../data/raw/festivals.json")
    build_foods_dataset("../data/raw/foods.json")
