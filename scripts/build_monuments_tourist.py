"""
BharatVerse — Phase 1 Script 3/4: Monuments & Tourist Places Dataset Builder
Generates monuments.json and tourist_places.json
Run: python build_monuments_tourist.py
"""

import json, os

MONUMENTS_DATA = [
    # UTTAR PRADESH
    {"id": "taj_mahal", "name": "Taj Mahal", "state_id": "uttar_pradesh",
     "city": "Agra", "type": "Mausoleum", "category": ["Mughal Architecture", "UNESCO World Heritage", "Wonder of World"],
     "era": "1632–1653", "dynasty": "Mughal", "built_by": "Emperor Shah Jahan",
     "coordinates": {"lat": 27.1751, "lng": 78.0421},
     "description": "The world's greatest monument to love — built by Mughal Emperor Shah Jahan in memory of his wife Mumtaz Mahal. Crafted from white Makrana marble with inlaid semi-precious stones, its symmetry and grandeur are unmatched.",
     "historical_importance": "UNESCO World Heritage Site, one of the Seven Wonders of the World. 20,000 workers and 1,000 elephants were involved in construction over 21 years.",
     "entry_fee": {"indian": "₹50", "foreign": "₹1,100", "children_under_15": "Free"},
     "visiting_hours": "Sunrise to Sunset (Friday closed for non-Muslims)",
     "best_time": "October to March; dawn for the best light",
     "vr_available": True, "popularity_score": 10.0, "unesco": True,
     "tags": ["wonder", "love", "marble", "mughal", "iconic", "sunrise"]},

    {"id": "agra_fort", "name": "Agra Fort", "state_id": "uttar_pradesh",
     "city": "Agra", "type": "Fort", "category": ["Mughal Architecture", "UNESCO World Heritage"],
     "era": "1565–1573", "dynasty": "Mughal", "built_by": "Emperor Akbar",
     "coordinates": {"lat": 27.1800, "lng": 78.0219},
     "description": "The red sandstone fortress on the Yamuna — the seat of Mughal power for over a century. Shah Jahan spent his final years imprisoned here, gazing at the Taj Mahal from its marble balcony.",
     "historical_importance": "UNESCO World Heritage Site. Served as the main residence of Mughal emperors. Contains Diwan-i-Khas, Diwan-i-Aam, Moti Masjid.",
     "entry_fee": {"indian": "₹40", "foreign": "₹600"},
     "visiting_hours": "Sunrise to Sunset (daily)",
     "best_time": "October to March",
     "vr_available": True, "popularity_score": 9.2, "unesco": True,
     "tags": ["fort", "mughal", "red sandstone", "river view", "history"]},

    {"id": "varanasi_ghats", "name": "Varanasi Ghats", "state_id": "uttar_pradesh",
     "city": "Varanasi", "type": "Ghats (Sacred Riverfront)", "category": ["Spiritual Heritage", "Living Heritage"],
     "era": "8th Century onwards", "dynasty": "Various", "built_by": "Maratha and other kingdoms",
     "coordinates": {"lat": 25.3176, "lng": 83.0130},
     "description": "The 84 ghats of Varanasi are the spiritual heart of India — stone steps descending to the holy Ganga where pilgrims bathe at dawn, bodies are cremated, sadhus meditate, and the nightly Ganga Aarti fills the air with fire, chants, and marigolds.",
     "historical_importance": "Varanasi is one of the oldest continuously inhabited cities on earth (>3,000 years). The Dashashwamedh Ghat and Manikarnika Ghat (cremation) are the most sacred.",
     "entry_fee": {"indian": "Free (boats chargeable)", "foreign": "Free"},
     "visiting_hours": "24 hours; dawn and evening Aarti are essential",
     "best_time": "October to March; Dev Deepawali in November",
     "vr_available": True, "popularity_score": 9.8, "unesco": False,
     "tags": ["sacred", "ghats", "ganga", "cremation", "aarti", "spiritual", "dawn"]},

    # RAJASTHAN
    {"id": "mehrangarh_fort", "name": "Mehrangarh Fort", "state_id": "rajasthan",
     "city": "Jodhpur", "type": "Fort", "category": ["Rajput Architecture", "Museum"],
     "era": "1459", "dynasty": "Rathore Rajput", "built_by": "Rao Jodha",
     "coordinates": {"lat": 26.2980, "lng": 73.0170},
     "description": "Perched 400 ft above the Blue City of Jodhpur on a sheer rocky outcrop, Mehrangarh is one of India's largest and most imposing forts. Its seven gates, each commemorating a victory, and the museum housing royal artifacts and howdahs are extraordinary.",
     "historical_importance": "Built in 1459 by Rao Jodha. The cannon-ball marks on Jai Pol gate are from a 19th-century battle. The museum holds one of India's finest collections of royal palanquins, arms, and textiles.",
     "entry_fee": {"indian": "₹100", "foreign": "₹600"},
     "visiting_hours": "9am–5pm daily",
     "best_time": "October to March",
     "vr_available": True, "popularity_score": 9.5, "unesco": True,
     "tags": ["fort", "rajput", "blue city", "museum", "perched", "imposing"]},

    {"id": "hawa_mahal", "name": "Hawa Mahal", "state_id": "rajasthan",
     "city": "Jaipur", "type": "Palace", "category": ["Rajput Architecture", "Unique Structure"],
     "era": "1799", "dynasty": "Kachwaha Rajput", "built_by": "Maharaja Sawai Pratap Singh",
     "coordinates": {"lat": 26.9239, "lng": 75.8267},
     "description": "The Palace of Winds — a five-storey pink sandstone facade with 953 intricately carved windows (jharokhas), designed to allow royal women to observe street life while remaining hidden behind the purdah. Its honeycomb lattice design also keeps the interior cool.",
     "historical_importance": "An architectural marvel designed by Lal Chand Ustad in the form of Lord Krishna's crown. Only 1.5 feet deep at its thinnest part.",
     "entry_fee": {"indian": "₹50", "foreign": "₹200"},
     "visiting_hours": "9am–5pm daily",
     "best_time": "October to March; sunrise for best photography",
     "vr_available": True, "popularity_score": 9.3, "unesco": False,
     "tags": ["palace", "pink city", "honeycomb", "photography", "iconic", "jaipur"]},

    {"id": "amber_fort", "name": "Amber Fort (Amer)", "state_id": "rajasthan",
     "city": "Jaipur", "type": "Fort-Palace", "category": ["Rajput Architecture", "UNESCO World Heritage", "Hill Fort"],
     "era": "1592", "dynasty": "Kachwaha Rajput", "built_by": "Raja Man Singh I",
     "coordinates": {"lat": 26.9855, "lng": 75.8513},
     "description": "A fusion of Hindu and Mughal architecture — Amber Fort rises from the Aravalli Hills above a lake, its Sheesh Mahal (Mirror Palace) covered in thousands of mirror fragments that create a constellation of stars from a single candle flame.",
     "historical_importance": "UNESCO World Heritage Site (Hill Forts of Rajasthan). Sheesh Mahal is considered one of the finest examples of mirror work in Rajput architecture.",
     "entry_fee": {"indian": "₹100", "foreign": "₹500"},
     "visiting_hours": "8am–5:30pm daily",
     "best_time": "October to March; evening light show",
     "vr_available": True, "popularity_score": 9.4, "unesco": True,
     "tags": ["fort", "mirror palace", "hilltop", "elephant ride", "UNESCO", "reflection"]},

    # MAHARASHTRA
    {"id": "ajanta_caves", "name": "Ajanta Caves", "state_id": "maharashtra",
     "city": "Aurangabad", "type": "Rock-Cut Caves", "category": ["Buddhist Architecture", "UNESCO World Heritage", "Ancient Art"],
     "era": "2nd Century BCE – 6th Century CE", "dynasty": "Satavahana / Vakataka", "built_by": "Buddhist Monks",
     "coordinates": {"lat": 20.5519, "lng": 75.7033},
     "description": "Carved entirely by hand from a horseshoe-shaped cliff, Ajanta's 30 caves contain the world's finest surviving ancient paintings. Buddha's life, Jataka tales, and scenes of ancient Indian society are depicted in vivid, sophisticated murals that inspired painters for centuries.",
     "historical_importance": "UNESCO World Heritage Site. The paintings date from 2nd century BCE, making them among the oldest surviving Indian artworks. The caves were forgotten for 1,300 years until rediscovered by a British officer in 1819.",
     "entry_fee": {"indian": "₹40", "foreign": "₹600"},
     "visiting_hours": "9am–5:30pm (Tuesday closed)",
     "best_time": "November to February",
     "vr_available": True, "popularity_score": 9.4, "unesco": True,
     "tags": ["caves", "Buddhist", "ancient paintings", "UNESCO", "rock-cut", "forgotten city"]},

    {"id": "ellora_caves", "name": "Ellora Caves", "state_id": "maharashtra",
     "city": "Aurangabad", "type": "Rock-Cut Caves", "category": ["Hindu / Buddhist / Jain Architecture", "UNESCO World Heritage"],
     "era": "6th–11th Century CE", "dynasty": "Rashtrakuta / Chalukya", "built_by": "Rashtrakuta Kings",
     "coordinates": {"lat": 20.0258, "lng": 75.1780},
     "description": "34 rock-cut temples of three religions — Buddhist, Hindu, and Jain — at one site, representing the religious tolerance of ancient India. Kailasa Temple (Cave 16) is the largest monolithic sculpture on earth, carved top-down from a single basalt cliff.",
     "historical_importance": "UNESCO World Heritage Site. Kailasa Temple required removing 200,000 tonnes of rock and took over 100 years to build. Dedicated to Lord Shiva.",
     "entry_fee": {"indian": "₹40", "foreign": "₹600"},
     "visiting_hours": "9am–5:30pm (Tuesday closed)",
     "best_time": "November to February",
     "vr_available": True, "popularity_score": 9.6, "unesco": True,
     "tags": ["caves", "Kailasa", "monolithic", "UNESCO", "three religions", "carved"]},

    # TAMIL NADU
    {"id": "meenakshi_temple", "name": "Meenakshi Amman Temple", "state_id": "tamil_nadu",
     "city": "Madurai", "type": "Temple", "category": ["Dravidian Architecture", "Living Temple", "Hindu"],
     "era": "6th Century CE (rebuilt 17th century)", "dynasty": "Nayak", "built_by": "King Thirumalai Nayak",
     "coordinates": {"lat": 9.9195, "lng": 78.1193},
     "description": "One of India's greatest living temples — a 14-gopuram (gateway tower) complex covering 45 acres. Each tower is covered in thousands of painted stucco figures of gods and mythical creatures. The temple's 'Hall of Thousand Pillars' reverberates with sacred music.",
     "historical_importance": "One of the most visited temples in India (30,000 visitors daily). The tallest gopuram (South Tower) stands 51.9 metres. The temple has its own shopping street inside.",
     "entry_fee": {"indian": "Free (₹50 for camera)", "foreign": "Free"},
     "visiting_hours": "5am–12:30pm, 4pm–10pm daily",
     "best_time": "October to March; Chithirai Festival in April",
     "vr_available": True, "popularity_score": 9.7, "unesco": False,
     "tags": ["temple", "Dravidian", "gopuram", "living temple", "Madurai", "colourful"]},

    {"id": "mahabalipuram", "name": "Shore Temple & Mahabalipuram", "state_id": "tamil_nadu",
     "city": "Mahabalipuram", "type": "Temple Complex", "category": ["Pallava Architecture", "UNESCO World Heritage", "Coastal"],
     "era": "7th–8th Century CE", "dynasty": "Pallava", "built_by": "King Narasimhavarman II",
     "coordinates": {"lat": 12.6269, "lng": 80.1927},
     "description": "A UNESCO World Heritage coastal temple complex with granite shore temples that have faced the Bay of Bengal for 1,300 years. The Descent of the Ganges rock relief (carved on two giant boulders) is the largest open-air bas-relief in the world.",
     "historical_importance": "UNESCO World Heritage Site. One of India's earliest stone temples. The 2004 tsunami briefly exposed ancient submerged structures believed to be the 'Seven Pagodas' described by early Chinese travelers.",
     "entry_fee": {"indian": "₹40", "foreign": "₹600"},
     "visiting_hours": "6am–6pm daily",
     "best_time": "November to February",
     "vr_available": True, "popularity_score": 9.1, "unesco": True,
     "tags": ["coastal", "UNESCO", "Pallava", "bas-relief", "shore temple", "ancient"]},

    # GUJARAT
    {"id": "somnath_temple", "name": "Somnath Temple", "state_id": "gujarat",
     "city": "Veraval", "type": "Temple", "category": ["Jyotirlinga", "Hindu", "Reconstructed Heritage"],
     "era": "Ancient (current structure 1951)", "dynasty": "Various", "built_by": "Multiple Kings",
     "coordinates": {"lat": 20.8880, "lng": 70.4014},
     "description": "The first of the twelve Jyotirlingas (manifestations of Shiva) and the site of one of India's most dramatic historical narratives — destroyed 17 times and rebuilt each time. The current temple stands defiantly with the Arabian Sea on three sides.",
     "historical_importance": "Looted by Mahmud of Ghazni in 1025 CE. The temple's resilience symbolises Hindu regeneration. Sardar Patel oversaw its reconstruction after independence.",
     "entry_fee": {"indian": "Free", "foreign": "Free"},
     "visiting_hours": "6am–9:30pm daily",
     "best_time": "October to March; Mahashivratri special",
     "vr_available": False, "popularity_score": 9.2, "unesco": False,
     "tags": ["Jyotirlinga", "Shiva", "resilience", "coastal", "pilgrimage", "rebuilt"]},

    # KARNATAKA
    {"id": "hampi", "name": "Hampi Ruins (Vijayanagara Empire)", "state_id": "karnataka",
     "city": "Hampi", "type": "Ruined City", "category": ["Vijayanagara Architecture", "UNESCO World Heritage", "Ancient Capital"],
     "era": "14th–16th Century CE", "dynasty": "Vijayanagara Empire", "built_by": "Krishnadevaraya and predecessors",
     "coordinates": {"lat": 15.3350, "lng": 76.4600},
     "description": "The ruined capital of the Vijayanagara Empire — once the world's second-largest medieval city (500,000 people). Spread across 26 sq km of surreal boulder-strewn landscape, with hundreds of temples, markets, stables, and the iconic stone chariot of Vittala Temple.",
     "historical_importance": "UNESCO World Heritage Site. At its peak in the 1500s, Hampi was richer than Rome. Destroyed in 1565 in the Battle of Talikota. The musical pillars of Vittala Temple each produce a different note when struck.",
     "entry_fee": {"indian": "₹40", "foreign": "₹600"},
     "visiting_hours": "Sunrise to Sunset",
     "best_time": "October to February",
     "vr_available": True, "popularity_score": 9.5, "unesco": True,
     "tags": ["ruins", "UNESCO", "Vijayanagara", "boulders", "stone chariot", "medieval city"]},

    {"id": "mysore_palace", "name": "Mysore Palace", "state_id": "karnataka",
     "city": "Mysore", "type": "Palace", "category": ["Indo-Saracenic Architecture", "Royal Palace"],
     "era": "1897–1912 (current structure)", "dynasty": "Wadiyar", "built_by": "Maharaja Krishnaraja Wadiyar IV",
     "coordinates": {"lat": 12.3052, "lng": 76.6552},
     "description": "India's second most visited monument after the Taj Mahal — an Indo-Saracenic architectural marvel with turquoise domes, painted halls, and golden thrones. On Sundays and during Dasara, 100,000 bulbs illuminate the palace in a breathtaking spectacle.",
     "historical_importance": "The Wadiyar dynasty's official residence for over a century. The Darbar Hall contains golden thrones used during Dasara. The painted ceilings depict scenes from the royal durbar.",
     "entry_fee": {"indian": "₹70", "foreign": "₹200"},
     "visiting_hours": "10am–5:30pm daily",
     "best_time": "October; Dasara Festival illumination",
     "vr_available": True, "popularity_score": 9.4, "unesco": False,
     "tags": ["palace", "illumination", "Dasara", "royal", "painted halls", "golden throne"]},

    # ODISHA
    {"id": "konark_sun_temple", "name": "Konark Sun Temple", "state_id": "odisha",
     "city": "Konark", "type": "Temple", "category": ["Kalinga Architecture", "UNESCO World Heritage", "Solar Heritage"],
     "era": "1250 CE", "dynasty": "Eastern Ganga", "built_by": "King Narasimhadeva I",
     "coordinates": {"lat": 19.8876, "lng": 86.0945},
     "description": "A 13th-century architectural marvel designed as a colossal chariot of the Sun God with 24 intricately carved wheels and 7 horses. The temple's erotic sculptures are as famous as its engineering. Called the Black Pagoda by ancient mariners for navigation.",
     "historical_importance": "UNESCO World Heritage Site. The 24 wheels function as precise sundials — you can read the time accurate to the minute from the shadows cast by the spokes.",
     "entry_fee": {"indian": "₹40", "foreign": "₹600"},
     "visiting_hours": "6am–8pm daily",
     "best_time": "December (Konark Dance Festival); October to March",
     "vr_available": True, "popularity_score": 9.3, "unesco": True,
     "tags": ["sundial", "chariot", "UNESCO", "solar", "Kalinga", "erotic sculpture", "nautical"]},

    # MADHYA PRADESH
    {"id": "khajuraho", "name": "Khajuraho Temples", "state_id": "madhya_pradesh",
     "city": "Khajuraho", "type": "Temple Complex", "category": ["Chandela Architecture", "UNESCO World Heritage", "Erotic Sculpture"],
     "era": "950–1050 CE", "dynasty": "Chandela Rajput", "built_by": "Chandela Kings",
     "coordinates": {"lat": 24.8318, "lng": 79.9199},
     "description": "85 temples originally (25 survive), covered in extraordinarily detailed carvings depicting every aspect of human life — spiritual, sensual, and everything in between. The Kandariya Mahadeva Temple rises 30m and has 900 carvings, including some of the world's finest erotic art.",
     "historical_importance": "UNESCO World Heritage Site. The erotic sculptures are interpreted as Tantric representations, astronomical alignments, and teachings about the transition from earthly to divine love.",
     "entry_fee": {"indian": "₹40", "foreign": "₹600"},
     "visiting_hours": "Sunrise to Sunset",
     "best_time": "February (Dance Festival) / October to March",
     "vr_available": True, "popularity_score": 9.2, "unesco": True,
     "tags": ["erotic sculpture", "UNESCO", "Chandela", "temple", "intricate carving", "sensual"]},

    # WEST BENGAL
    {"id": "victoria_memorial", "name": "Victoria Memorial", "state_id": "west_bengal",
     "city": "Kolkata", "type": "Memorial Museum", "category": ["British Colonial", "Museum", "White Marble"],
     "era": "1906–1921", "dynasty": "British Colonial", "built_by": "Lord Curzon / British India",
     "coordinates": {"lat": 22.5448, "lng": 88.3426},
     "description": "The crown jewel of Kolkata — a magnificent white Makrana marble building combining Mughal and British Renaissance architecture, built to commemorate Queen Victoria's reign. Its gardens, museum, and the bronze Angel of Victory atop the dome dominate the Maidan.",
     "historical_importance": "Contains 25 galleries with 28,000 artefacts from the British colonial period. The building took 15 years to construct using the same marble as the Taj Mahal.",
     "entry_fee": {"indian": "₹30", "foreign": "₹500"},
     "visiting_hours": "10am–5pm (Monday closed); Garden: 5:30am–7pm",
     "best_time": "October to March",
     "vr_available": False, "popularity_score": 9.0, "unesco": False,
     "tags": ["colonial", "marble", "museum", "Kolkata", "British era", "garden"]},

    # BIHAR
    {"id": "mahabodhi_temple", "name": "Mahabodhi Temple, Bodh Gaya", "state_id": "bihar",
     "city": "Bodh Gaya", "type": "Temple", "category": ["Buddhist Architecture", "UNESCO World Heritage", "Pilgrimage"],
     "era": "3rd Century BCE (current 5th–6th Century CE)", "dynasty": "Maurya / Gupta", "built_by": "Emperor Ashoka (original)",
     "coordinates": {"lat": 24.6961, "lng": 84.9914},
     "description": "The most sacred Buddhist site on earth — the spot where Siddhartha Gautama attained enlightenment under the Bodhi tree. The 55-metre Mahabodhi Temple and its surrounding complex draw millions of Buddhist pilgrims annually from across Asia.",
     "historical_importance": "UNESCO World Heritage Site. The Bodhi tree is a direct descendant of the original tree under which the Buddha attained enlightenment in 528 BCE. Ashoka's original temple base still survives.",
     "entry_fee": {"indian": "Free", "foreign": "Free"},
     "visiting_hours": "5am–9pm daily",
     "best_time": "October to March; Buddha Purnima",
     "vr_available": True, "popularity_score": 9.5, "unesco": True,
     "tags": ["Buddhist", "enlightenment", "UNESCO", "Bodhi tree", "pilgrimage", "sacred"]},

    # TELANGANA
    {"id": "charminar", "name": "Charminar", "state_id": "telangana",
     "city": "Hyderabad", "type": "Monument", "category": ["Indo-Islamic Architecture", "City Landmark"],
     "era": "1591", "dynasty": "Qutb Shahi", "built_by": "Sultan Muhammad Quli Qutb Shah",
     "coordinates": {"lat": 17.3616, "lng": 78.4747},
     "description": "Hyderabad's defining icon — a triumphal arch with four minarets (char = four, minar = tower) built in 1591 to commemorate the end of a plague. The mosque on the top floor, the bazaars around it, and the laad bazaar (bangle market) are living heritage.",
     "historical_importance": "Built to mark the founding of Hyderabad. The surrounding Charminar bazaar area is still one of India's busiest traditional markets, famous for pearls, bangles, and biryani.",
     "entry_fee": {"indian": "₹25", "foreign": "₹300"},
     "visiting_hours": "9:30am–5:30pm daily",
     "best_time": "October to February; Ramadan evenings are magical",
     "vr_available": False, "popularity_score": 9.3, "unesco": False,
     "tags": ["icon", "four towers", "Qutb Shahi", "bazaar", "pearls", "Hyderabad"]},

    # PUNJAB
    {"id": "golden_temple", "name": "Golden Temple (Harmandir Sahib)", "state_id": "punjab",
     "city": "Amritsar", "type": "Gurdwara (Sikh Temple)", "category": ["Sikh Architecture", "Spiritual", "Living Heritage"],
     "era": "1577 (1604 completed)", "dynasty": "Sikh Gurus", "built_by": "Guru Arjan Dev Ji",
     "coordinates": {"lat": 31.6200, "lng": 74.8765},
     "description": "The holiest shrine in Sikhism and one of the world's most visited places of worship — a resplendent gold-clad temple in the centre of the sacred Amrit Sarovar (Pool of Immortality). Serves 100,000 free meals daily regardless of faith (Langar).",
     "historical_importance": "The Guru Granth Sahib (Sikh scripture) is installed here. The temple's four doors face all directions, symbolising its openness to all. Attacked in 1984 (Operation Blue Star), rebuilt and stronger.",
     "entry_fee": {"indian": "Free", "foreign": "Free"},
     "visiting_hours": "24 hours (always open)",
     "best_time": "October to March; Baisakhi and Gurpurabs",
     "vr_available": True, "popularity_score": 9.9, "unesco": False,
     "tags": ["gold", "Sikh", "free food", "sacred pool", "24 hours", "pilgrimage", "inclusive"]},

    # HIMACHAL PRADESH
    {"id": "hadimba_temple", "name": "Hadimba Temple", "state_id": "himachal_pradesh",
     "city": "Manali", "type": "Temple", "category": ["Himachali Architecture", "Forest Temple", "Pagoda Style"],
     "era": "1553", "dynasty": "Kullu Kingdom", "built_by": "Maharaja Bahadur Singh",
     "coordinates": {"lat": 32.2396, "lng": 77.1887},
     "description": "A unique wooden pagoda temple with a four-tiered roof emerging from a cedar forest — dedicated to Hadimba Devi, the wife of the Mahabharata's Bhima. The carved wooden doorway is an intricate masterpiece; the interior is a natural cave with a rock as the deity.",
     "historical_importance": "One of India's few temples in which a natural rock formation is worshipped as the deity. The cedar wood carving on the four-tiered shikhara took over a year.",
     "entry_fee": {"indian": "Free", "foreign": "Free"},
     "visiting_hours": "8am–6pm daily",
     "best_time": "March to June / September to November",
     "vr_available": False, "popularity_score": 8.8, "unesco": False,
     "tags": ["wooden", "pagoda", "forest", "cedar", "Manali", "unique", "cave deity"]},
]

TOURIST_PLACES_DATA = [
    # HIMACHAL PRADESH
    {"id": "spiti_valley", "name": "Spiti Valley", "state_id": "himachal_pradesh",
     "type": "High-Altitude Desert Valley", "category": ["Adventure", "Buddhist Heritage", "Himalayan"],
     "coordinates": {"lat": 32.2461, "lng": 78.0339},
     "description": "A cold desert mountain valley in the Himalayas at 3,800m altitude — home to ancient Tibetan Buddhist monasteries (Key, Tabo), fossilised sea creatures, snow leopards, and one of the most dramatic landscapes on earth. The world at the roof of India.",
     "best_time_to_visit": "June to September (road open); February (frozen river trek)",
     "activities": ["Monastery visits", "Snow leopard spotting", "Fossil hunting", "Chandratal Lake camping", "Frozen river trek"],
     "nearest_airport": "Kullu-Manali Airport (200km)",
     "travel_tips": ["Permit required for Inner Line", "Altitude sickness precaution essential", "Limited ATMs/network", "Carry extra cash and medicines"],
     "hidden_gem": True, "popularity_score": 9.2,
     "tags": ["adventure", "Buddhist", "high altitude", "remote", "monasteries", "snow leopard"]},

    {"id": "kasol", "name": "Kasol & Kheerganga", "state_id": "himachal_pradesh",
     "type": "Riverside Village / Trek", "category": ["Adventure", "Nature", "Backpacker"],
     "coordinates": {"lat": 32.0083, "lng": 77.3167},
     "description": "Kasol is a tiny Parvati Valley village that has become India's trekking capital — surrounded by pine forests, the Parvati River, and Israeli cafes. The 13km Kheerganga trek ends at natural hot water springs with Himalayan views.",
     "best_time_to_visit": "March to June / September to November",
     "activities": ["Kheerganga trek", "Camping", "River crossing", "Chalal village walk", "Star-gazing"],
     "nearest_airport": "Kullu-Manali Airport (75km)",
     "travel_tips": ["Register trek at Barshaini", "Don't litter on trails", "Extremely cold nights"],
     "hidden_gem": False, "popularity_score": 8.8,
     "tags": ["trek", "backpacker", "river", "hot springs", "pine forests", "youth travel"]},

    # KERALA
    {"id": "alleppey_backwaters", "name": "Alleppey (Alappuzha) Backwaters", "state_id": "kerala",
     "type": "Backwater Network", "category": ["Nature", "Unique Experience", "Houseboat"],
     "coordinates": {"lat": 9.4981, "lng": 76.3388},
     "description": "Venice of the East — 1,500 km of interconnected canals, lakes, and rivers where rice paddy fields meet the Arabian Sea. Overnight houseboat stays drifting past coconut trees, fishing nets, and villages untouched by roads.",
     "best_time_to_visit": "September to March (Nehru Trophy Boat Race in August)",
     "activities": ["Houseboat stay", "Snake boat race viewing", "Village canoe tour", "Coir factory visit", "Sunrise kayaking"],
     "nearest_airport": "Cochin International Airport (75km)",
     "travel_tips": ["Book houseboats 3 months ahead in peak season", "Negotiate directly for better rates", "The best experience is a full overnight stay"],
     "hidden_gem": False, "popularity_score": 9.5,
     "tags": ["houseboat", "canals", "nature", "sunset", "boat race", "coconut"]},

    {"id": "munnar", "name": "Munnar Tea Gardens", "state_id": "kerala",
     "type": "Hill Station / Tea Estates", "category": ["Nature", "Adventure", "Hill Station"],
     "coordinates": {"lat": 10.0889, "lng": 77.0595},
     "description": "Perched at 1,600m in the Western Ghats, Munnar's endless rolling hills carpeted in emerald tea bushes is one of India's most iconic landscapes. Headquarters of Kanan Devan Hills — India's largest tea plantation.",
     "best_time_to_visit": "September to May (avoid July-August peak monsoon)",
     "activities": ["Tea garden walk", "Eravikulam National Park (Nilgiri Tahr)", "Mattupetty Dam boat ride", "Top Station viewpoint", "Tata Tea Museum"],
     "nearest_airport": "Cochin International Airport (110km)",
     "travel_tips": ["Hire a local guide for plantation walks", "The road from Cochin is spectacular but winding"],
     "hidden_gem": False, "popularity_score": 9.3,
     "tags": ["tea", "green hills", "misty", "nature", "cool climate", "trekking"]},

    # RAJASTHAN
    {"id": "jaisalmer", "name": "Jaisalmer (Golden City)", "state_id": "rajasthan",
     "type": "Living Fort City / Desert", "category": ["Heritage", "Adventure", "Desert"],
     "coordinates": {"lat": 26.9157, "lng": 70.9083},
     "description": "A golden sandstone city rising from the Thar Desert — the living Jaisalmer Fort still has 4,000 inhabitants. Camel safaris into the Sam Sand Dunes, ornate havelis with intricate jaali latticework, and one of India's most romantic sunsets.",
     "best_time_to_visit": "October to March (Desert Festival in February)",
     "activities": ["Camel safari at Sam Dunes", "Jaisalmer Fort exploration", "Patwon Ki Haveli visit", "Gadisar Lake sunset", "Desert camping under stars"],
     "nearest_airport": "Jaisalmer Airport (15km, limited flights)",
     "travel_tips": ["Stay inside the living fort for atmosphere", "Negotiate camel safari prices", "Sunrise and sunset are magical in the dunes"],
     "hidden_gem": False, "popularity_score": 9.4,
     "tags": ["desert", "fort", "camel", "golden city", "sunset", "camping", "remote"]},

    {"id": "ranthambore", "name": "Ranthambore Tiger Reserve", "state_id": "rajasthan",
     "type": "Wildlife Sanctuary / Tiger Reserve", "category": ["Wildlife", "Nature", "Adventure"],
     "coordinates": {"lat": 26.0173, "lng": 76.5026},
     "description": "India's most famous tiger territory — a landscape of crumbling Mughal ruins, ancient lakes, and dense forest where Bengal tigers are frequently spotted in broad daylight. The juxtaposition of Ranthambore Fort ruins with tigers below is unique.",
     "best_time_to_visit": "October to June (July-September: monsoon closure)",
     "activities": ["Tiger safari (Jeep/Canter)", "Bird watching (300+ species)", "Ranthambore Fort (UNESCO)", "Padam Talao lake photography"],
     "nearest_airport": "Jaipur Airport (180km)",
     "travel_tips": ["Book safaris 90 days in advance online", "Zone 1-5 have most tiger sightings", "Morning safaris are better than afternoon"],
     "hidden_gem": False, "popularity_score": 9.2,
     "tags": ["tigers", "wildlife", "jungle", "safari", "photography", "Mughal ruins"]},

    # SIKKIM
    {"id": "gurudongmar_lake", "name": "Gurudongmar Lake", "state_id": "sikkim",
     "type": "High-Altitude Lake", "category": ["Nature", "Spiritual", "Adventure"],
     "coordinates": {"lat": 27.9786, "lng": 88.7124},
     "description": "One of the highest lakes in the world at 17,800 ft — a sacred body of water for Sikhs, Buddhists, and Hindus. Half the lake reportedly stays unfrozen even in -40°C winters, believed to be blessed by Guru Nanak. The azure water against snow peaks is otherworldly.",
     "best_time_to_visit": "May to June / October to November",
     "activities": ["Lake visit", "Yak photography", "Kanchenjunga views", "North Sikkim circuit"],
     "nearest_airport": "Bagdogra Airport (170km)",
     "travel_tips": ["Inner Line Permit required", "Altitude sickness is real at 17,800 ft — acclimatise in Gangtok for 2 days", "Only accessible by jeep/SUV"],
     "hidden_gem": False, "popularity_score": 9.1,
     "tags": ["high altitude", "sacred lake", "Guru Nanak", "blue water", "remote", "Kanchenjunga"]},

    # MEGHALAYA
    {"id": "living_root_bridges", "name": "Living Root Bridges, Meghalaya", "state_id": "meghalaya",
     "type": "Natural Living Structure", "category": ["Nature", "Adventure", "Unique"],
     "coordinates": {"lat": 25.2637, "lng": 91.8788},
     "description": "Bioengineering centuries before the term existed — the Khasi tribe trains rubber fig tree roots across rivers, creating bridges that grow stronger over time. The Double Decker Root Bridge at Nongriat requires 3,000 steps to reach but rewards with a living, breathing wonder.",
     "best_time_to_visit": "September to May",
     "activities": ["Root bridge trek (3,000 steps)", "Swimming in crystal pools", "Mawlynnong cleanest village visit", "Dawki crystal-clear river boat ride"],
     "nearest_airport": "Shillong Airport (80km)",
     "travel_tips": ["Trek is strenuous — carry water and wear good shoes", "Hire a local guide from Tyrna village", "Stay overnight in Nongriat village"],
     "hidden_gem": False, "popularity_score": 9.0,
     "tags": ["living bridges", "trek", "jungle", "bioengineering", "Khasi", "unique", "roots"]},

    # ASSAM
    {"id": "kaziranga", "name": "Kaziranga National Park", "state_id": "assam",
     "type": "National Park", "category": ["Wildlife", "UNESCO World Heritage", "Rhino"],
     "coordinates": {"lat": 26.5775, "lng": 93.1711},
     "description": "The last stronghold of the Great One-Horned Rhinoceros — Kaziranga contains more rhinos than anywhere on earth (over 2,400). Two-thirds of the world's remaining population lives here. Elephants, tigers, and wild water buffalo roam the Brahmaputra floodplains.",
     "best_time_to_visit": "November to April (Park closed May-October: floods)",
     "activities": ["Elephant safari (rhino territory)", "Jeep safari", "Bird watching (500+ species)", "Brahmaputra river cruise", "Tea garden visit"],
     "nearest_airport": "Jorhat Airport (100km)",
     "travel_tips": ["Elephant safaris start at 5:30am — book in advance", "Stay at Diphlu River Lodge for the best access", "Binoculars essential"],
     "hidden_gem": False, "popularity_score": 9.3,
     "tags": ["rhino", "UNESCO", "elephant safari", "wildlife", "floodplains", "biodiversity"]},

    # UTTARAKHAND
    {"id": "valley_of_flowers", "name": "Valley of Flowers", "state_id": "uttarakhand",
     "type": "Alpine Meadow", "category": ["Nature", "UNESCO World Heritage", "Trek"],
     "coordinates": {"lat": 30.7280, "lng": 79.6050},
     "description": "A high-altitude Himalayan valley that becomes a carpet of wildflowers from July to September — 300+ species including Himalayan Blue Poppy, Cobra Lily, and Marsh Marigold, covering 87 sq km at 11,000 ft. Called 'The Himalayan Garden of Eden' by Frank Smythe who named it in 1931.",
     "best_time_to_visit": "July to September (flowers in bloom)",
     "activities": ["Valley trekking (4km through flowers)", "Hemkund Sahib pilgrimage", "Bird watching", "Photography"],
     "nearest_airport": "Jolly Grant Airport Dehradun (273km)",
     "travel_tips": ["5-day trek from Govindghat", "No camping inside the valley", "Hemkund Sahib at 15,200 ft requires fitness preparation"],
     "hidden_gem": False, "popularity_score": 9.1,
     "tags": ["flowers", "UNESCO", "alpine", "trek", "Himalayan", "paradise", "seasonal"]},

    # MADHYA PRADESH
    {"id": "kanha_tiger_reserve", "name": "Kanha Tiger Reserve", "state_id": "madhya_pradesh",
     "type": "Tiger Reserve / National Park", "category": ["Wildlife", "Nature", "Adventure"],
     "coordinates": {"lat": 22.2700, "lng": 80.6106},
     "description": "The inspiration for Rudyard Kipling's Jungle Book — a 940 sq km reserve of sal forests and meadows (maidans) in central India. India's most responsible wildlife tourism with excellent lodge infrastructure and regular tiger, barasingha (hard ground swamp deer), and wild dog sightings.",
     "best_time_to_visit": "October to June (closed July-September)",
     "activities": ["Tiger safari", "Barasingha viewing at Sondar meadow", "Night stays at eco-lodges", "Village interaction", "Bird watching"],
     "nearest_airport": "Jabalpur Airport (165km)",
     "travel_tips": ["Book safaris and lodges 3-4 months ahead in winter", "Kanha zone has best tiger density", "Sunrise safaris yield the most wildlife"],
     "hidden_gem": False, "popularity_score": 9.2,
     "tags": ["tigers", "jungle book", "wildlife", "barasingha", "sal forest", "photography"]},

    # ODISHA
    {"id": "chilika_lake", "name": "Chilika Lake", "state_id": "odisha",
     "type": "Lagoon / Wetland", "category": ["Nature", "Wildlife", "Boating"],
     "coordinates": {"lat": 19.7000, "lng": 85.3167},
     "description": "Asia's largest coastal lagoon and India's most important bird sanctuary — over a million migratory birds from Central Asia, the Himalayas, and Siberia winter here. Home to India's largest colony of Irrawaddy dolphins. Chilika's silver waters at dawn are surreal.",
     "best_time_to_visit": "November to February (migratory birds peak)",
     "activities": ["Dolphin spotting boat ride", "Bird watching at Nalabana Island", "Kalijai Temple visit", "Chilika Utsav (December festival)"],
     "nearest_airport": "Bhubaneswar Airport (100km)",
     "travel_tips": ["Nalabana Island is restricted – enter only with guide", "Dawn boat rides have best dolphin sightings", "The lake has significant fishermen communities"],
     "hidden_gem": False, "popularity_score": 8.9,
     "tags": ["birds", "dolphins", "lagoon", "migratory", "boat ride", "Asia's largest"]},

    # GOA
    {"id": "dudhsagar_falls", "name": "Dudhsagar Falls", "state_id": "goa",
     "type": "Waterfall", "category": ["Nature", "Adventure", "Hidden Gem"],
     "coordinates": {"lat": 15.3142, "lng": 74.3148},
     "description": "India's second-highest waterfall — a four-tiered cascade of white foam (Dudhsagar means 'Sea of Milk') plunging 310m off the Western Ghats, with a railway bridge crossing in front of it. The monsoon spectacle of the train crossing the falls is iconic.",
     "best_time_to_visit": "June to December (peak monsoon = peak falls)",
     "activities": ["Jeep safari through Bhagwan Mahaveer Wildlife Sanctuary", "Swimming in the pool below the falls", "Train photography", "Spice plantation visit nearby"],
     "nearest_airport": "Goa International Airport (100km)",
     "travel_tips": ["Accessible only by 4WD jeep – no personal vehicles", "Check train timings for the bridge photo", "Monsoon is slippery – wear proper footwear"],
     "hidden_gem": False, "popularity_score": 8.9,
     "tags": ["waterfall", "train bridge", "monsoon", "jungle", "swimming", "iconic photo"]},

    # GUJARAT
    {"id": "rann_of_kutch", "name": "Rann of Kutch", "state_id": "gujarat",
     "type": "Salt Desert", "category": ["Nature", "Cultural", "Unique Landscape"],
     "coordinates": {"lat": 23.8333, "lng": 69.7500},
     "description": "The world's largest salt desert — a stark white expanse that stretches to the horizon, especially magical under a full moon. In winter, flamingos turn parts of the Rann pink. The Kutchi people's embroidered textiles and handicrafts are extraordinary.",
     "best_time_to_visit": "November to February (Rann Utsav festival)",
     "activities": ["Full moon walk on white salt", "Flamingo viewing at Flamingo City", "Kutchi handicraft village tour", "Camel and horse safaris", "Bhunga (circular hut) stay"],
     "nearest_airport": "Bhuj Airport (80km)",
     "travel_tips": ["Book during Rann Utsav for cultural experience", "Full moon nights are unmissable", "Night temperatures can drop to 5°C"],
     "hidden_gem": False, "popularity_score": 9.3,
     "tags": ["salt desert", "flamingos", "full moon", "handicrafts", "white desert", "unique"]},
]


def build_monuments_dataset(output_path):
    dataset = {
        "meta": {"version": "1.0", "total": len(MONUMENTS_DATA),
                 "description": "Monuments, temples, forts and palaces dataset for BharatVerse"},
        "monuments": MONUMENTS_DATA
    }
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(dataset, f, indent=2, ensure_ascii=False)

    unesco_count = sum(1 for m in MONUMENTS_DATA if m.get("unesco"))
    vr_count = sum(1 for m in MONUMENTS_DATA if m.get("vr_available"))
    print(f"✅  Monuments dataset: {len(MONUMENTS_DATA)} monuments → {output_path}")
    print(f"   UNESCO sites: {unesco_count} | VR-ready: {vr_count}")
    return dataset


def build_tourist_places_dataset(output_path):
    dataset = {
        "meta": {"version": "1.0", "total": len(TOURIST_PLACES_DATA),
                 "description": "Tourist places and nature spots dataset for BharatVerse"},
        "tourist_places": TOURIST_PLACES_DATA
    }
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(dataset, f, indent=2, ensure_ascii=False)

    hidden_gems = sum(1 for t in TOURIST_PLACES_DATA if t.get("hidden_gem"))
    print(f"✅  Tourist places dataset: {len(TOURIST_PLACES_DATA)} places → {output_path}")
    print(f"   Hidden gems: {hidden_gems}")
    return dataset


if __name__ == "__main__":
    build_monuments_dataset("../data/raw/monuments.json")
    build_tourist_places_dataset("../data/raw/tourist_places.json")
