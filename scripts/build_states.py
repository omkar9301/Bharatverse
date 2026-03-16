"""
BharatVerse — Phase 1 Script 1/4: States Master Dataset Builder
Generates states.json with full cultural metadata for all 28 states + 8 UTs
Run: python build_states.py
"""

import json, os

STATES_DATA = [
    {
        "id": "maharashtra", "name": "Maharashtra", "capital": "Mumbai",
        "largest_city": "Mumbai", "region": "West",
        "area_km2": 307713, "population": 112374333,
        "languages": ["Marathi", "Hindi", "English"],
        "coordinates": {"lat": 19.7515, "lng": 75.7139},
        "description": "Maharashtra is the financial powerhouse of India, home to Bollywood, ancient cave art at Ajanta & Ellora, and a 720 km coastline. Its cuisine ranges from fiery Kolhapuri to delicate Konkan seafood.",
        "cultural_tags": ["Bollywood", "Caves", "Forts", "Coastal", "Finance", "Theatre"],
        "known_for": ["Ajanta Caves", "Gateway of India", "Shivaji's forts", "Lavani dance", "Ganesh Chaturthi"],
        "best_time_to_visit": "October to March", "climate": "Tropical",
        "unesco_sites": ["Ajanta Caves", "Ellora Caves", "Elephanta Caves"],
        "state_animal": "Giant Squirrel", "state_bird": "Green Pigeon", "state_flower": "Jarul",
        "neighboring_states": ["Gujarat", "Madhya Pradesh", "Chhattisgarh", "Telangana", "Karnataka", "Goa"],
        "interest_tags": ["heritage", "foodie", "adventure", "spiritual", "nature"]
    },
    {
        "id": "rajasthan", "name": "Rajasthan", "capital": "Jaipur",
        "largest_city": "Jaipur", "region": "North-West",
        "area_km2": 342239, "population": 68548437,
        "languages": ["Rajasthani", "Hindi"],
        "coordinates": {"lat": 27.0238, "lng": 74.2179},
        "description": "The Land of Kings — Rajasthan is India's largest state by area, famous for golden deserts, magnificent forts, vibrant festivals, and royal heritage. Every city tells a story of Rajput valor and artistry.",
        "cultural_tags": ["Royalty", "Desert", "Forts", "Palaces", "Folk Art", "Crafts"],
        "known_for": ["Hawa Mahal", "Mehrangarh Fort", "Thar Desert", "Pushkar Fair", "Blue City Jodhpur"],
        "best_time_to_visit": "October to March", "climate": "Arid",
        "unesco_sites": ["Hill Forts of Rajasthan", "Jantar Mantar"],
        "state_animal": "Camel", "state_bird": "Great Indian Bustard", "state_flower": "Rohida",
        "neighboring_states": ["Punjab", "Haryana", "Uttar Pradesh", "Madhya Pradesh", "Gujarat"],
        "interest_tags": ["heritage", "adventure", "spiritual", "nature"]
    },
    {
        "id": "kerala", "name": "Kerala", "capital": "Thiruvananthapuram",
        "largest_city": "Thiruvananthapuram", "region": "South",
        "area_km2": 38852, "population": 33406061,
        "languages": ["Malayalam", "Tamil", "Kannada"],
        "coordinates": {"lat": 10.8505, "lng": 76.2711},
        "description": "God's Own Country — Kerala enchants with emerald backwaters, spice-scented tea gardens, pristine beaches, and Ayurvedic traditions. One of India's most literate and progressive states.",
        "cultural_tags": ["Backwaters", "Spices", "Ayurveda", "Kathakali", "Tea Gardens", "Wildlife"],
        "known_for": ["Alleppey Backwaters", "Munnar Tea Estates", "Kathakali Dance", "Onam Festival", "Periyar Wildlife"],
        "best_time_to_visit": "September to March", "climate": "Tropical Monsoon",
        "unesco_sites": ["Western Ghats"],
        "state_animal": "Elephant", "state_bird": "Great Hornbill", "state_flower": "Kanikonna",
        "neighboring_states": ["Tamil Nadu", "Karnataka"],
        "interest_tags": ["nature", "spiritual", "foodie", "adventure"]
    },
    {
        "id": "tamil_nadu", "name": "Tamil Nadu", "capital": "Chennai",
        "largest_city": "Chennai", "region": "South",
        "area_km2": 130058, "population": 72147030,
        "languages": ["Tamil", "Telugu", "Kannada"],
        "coordinates": {"lat": 11.1271, "lng": 78.6569},
        "description": "The temple state of India, Tamil Nadu preserves the oldest living Dravidian civilization. Classical Carnatic music, Bharatanatyam dance, and a coastline full of ancient port cities define its soul.",
        "cultural_tags": ["Temples", "Dravidian", "Classical Music", "Dance", "Silk", "Cuisine"],
        "known_for": ["Meenakshi Amman Temple", "Marina Beach", "Mahabalipuram", "Pongal Festival", "Chettinad Cuisine"],
        "best_time_to_visit": "November to February", "climate": "Tropical",
        "unesco_sites": ["Group of Monuments at Mahabalipuram", "Great Living Chola Temples"],
        "state_animal": "Nilgiri Tahr", "state_bird": "Emerald Dove", "state_flower": "Gloriosa Lily",
        "neighboring_states": ["Kerala", "Karnataka", "Andhra Pradesh"],
        "interest_tags": ["heritage", "spiritual", "foodie", "nature"]
    },
    {
        "id": "gujarat", "name": "Gujarat", "capital": "Gandhinagar",
        "largest_city": "Ahmedabad", "region": "West",
        "area_km2": 196024, "population": 60439692,
        "languages": ["Gujarati", "Hindi"],
        "coordinates": {"lat": 22.2587, "lng": 71.1924},
        "description": "Gujarat, birthplace of Mahatma Gandhi, is a land of entrepreneurial spirit, colorful festivals, and extraordinary natural diversity — from the last Asiatic lions at Gir to the ancient city of Dholavira.",
        "cultural_tags": ["Textiles", "Business", "Garba", "Coastal", "Wildlife", "Crafts"],
        "known_for": ["Rann of Kutch", "Gir National Park", "Navratri Garba", "Ahmedabad Heritage Walk", "Sabarmati Ashram"],
        "best_time_to_visit": "October to March", "climate": "Semi-arid",
        "unesco_sites": ["Historic City of Ahmedabad", "Champaner-Pavagadh", "Dholavira"],
        "state_animal": "Asiatic Lion", "state_bird": "Greater Flamingo", "state_flower": "Marigold",
        "neighboring_states": ["Rajasthan", "Madhya Pradesh", "Maharashtra"],
        "interest_tags": ["heritage", "nature", "adventure", "spiritual"]
    },
    {
        "id": "west_bengal", "name": "West Bengal", "capital": "Kolkata",
        "largest_city": "Kolkata", "region": "East",
        "area_km2": 88752, "population": 91276115,
        "languages": ["Bengali", "Hindi", "Urdu"],
        "coordinates": {"lat": 22.9868, "lng": 87.8550},
        "description": "West Bengal is the intellectual and cultural heartbeat of India — home to Rabindranath Tagore, Durga Puja, the Sundarbans mangrove delta, and some of India's finest literature and cinema.",
        "cultural_tags": ["Literature", "Art", "Durga Puja", "Mustard", "Sweets", "Cinema"],
        "known_for": ["Durga Puja", "Darjeeling Tea", "Sundarbans", "Howrah Bridge", "Rabindra Sangeet"],
        "best_time_to_visit": "October to March", "climate": "Tropical Wet",
        "unesco_sites": ["Sundarbans National Park"],
        "state_animal": "Fishing Cat", "state_bird": "White-throated Kingfisher", "state_flower": "Night Jasmine",
        "neighboring_states": ["Odisha", "Jharkhand", "Bihar", "Sikkim", "Assam"],
        "interest_tags": ["heritage", "nature", "foodie", "spiritual"]
    },
    {
        "id": "uttar_pradesh", "name": "Uttar Pradesh", "capital": "Lucknow",
        "largest_city": "Lucknow", "region": "North",
        "area_km2": 240928, "population": 199812341,
        "languages": ["Hindi", "Urdu", "Bhojpuri"],
        "coordinates": {"lat": 26.8467, "lng": 80.9462},
        "description": "India's most populous state holds the country's spiritual soul — Varanasi, Mathura, Ayodhya. It's also home to the Taj Mahal, one of the most visited monuments on earth.",
        "cultural_tags": ["Spirituality", "Mughal", "Ghats", "Pilgrimage", "Classical Dance", "Chikankari"],
        "known_for": ["Taj Mahal", "Varanasi Ghats", "Kumbh Mela", "Lucknow Nawabi Cuisine", "Mathura-Vrindavan"],
        "best_time_to_visit": "October to March", "climate": "Subtropical",
        "unesco_sites": ["Taj Mahal", "Agra Fort", "Fatehpur Sikri"],
        "state_animal": "Barasingha", "state_bird": "Sarus Crane", "state_flower": "Palash",
        "neighboring_states": ["Himachal Pradesh", "Haryana", "Rajasthan", "Madhya Pradesh", "Chhattisgarh", "Bihar", "Uttarakhand"],
        "interest_tags": ["spiritual", "heritage", "foodie", "adventure"]
    },
    {
        "id": "karnataka", "name": "Karnataka", "capital": "Bengaluru",
        "largest_city": "Bengaluru", "region": "South",
        "area_km2": 191791, "population": 61095297,
        "languages": ["Kannada", "Telugu", "Tamil", "Urdu"],
        "coordinates": {"lat": 15.3173, "lng": 75.7139},
        "description": "Silicon Valley of India meets the ancient Vijayanagara Empire. Karnataka blends tech innovation with UNESCO World Heritage temples at Hampi, coffee estates in Coorg, and wild tigers in Nagarhole.",
        "cultural_tags": ["Tech", "Temples", "Coffee", "Wildlife", "Silk", "Classical Music"],
        "known_for": ["Hampi Ruins", "Mysore Palace", "Coorg Coffee", "Nagarhole Tigers", "Udupi Cuisine"],
        "best_time_to_visit": "October to March", "climate": "Tropical",
        "unesco_sites": ["Group of Monuments at Hampi", "Group of Monuments at Pattadakal"],
        "state_animal": "Indian Elephant", "state_bird": "Indian Roller", "state_flower": "Lotus",
        "neighboring_states": ["Goa", "Maharashtra", "Telangana", "Andhra Pradesh", "Tamil Nadu", "Kerala"],
        "interest_tags": ["heritage", "nature", "foodie", "adventure", "spiritual"]
    },
    {
        "id": "punjab", "name": "Punjab", "capital": "Chandigarh",
        "largest_city": "Ludhiana", "region": "North",
        "area_km2": 50362, "population": 27743338,
        "languages": ["Punjabi", "Hindi"],
        "coordinates": {"lat": 31.1471, "lng": 75.3412},
        "description": "The land of five rivers, Punjab is India's bread basket and spiritual home of Sikhism. From the Golden Temple to Bhangra beats and buttery Dal Makhani, Punjab is pure abundance and energy.",
        "cultural_tags": ["Sikhism", "Agriculture", "Bhangra", "Food", "Hospitality", "Valor"],
        "known_for": ["Golden Temple", "Wagah Border", "Bhangra Dance", "Butter Chicken", "Vaisakhi Festival"],
        "best_time_to_visit": "October to March", "climate": "Subtropical",
        "unesco_sites": [],
        "state_animal": "Blackbuck", "state_bird": "Northern Goshawk", "state_flower": "Gladiolus",
        "neighboring_states": ["Jammu & Kashmir", "Himachal Pradesh", "Haryana", "Rajasthan"],
        "interest_tags": ["spiritual", "foodie", "heritage", "adventure"]
    },
    {
        "id": "himachal_pradesh", "name": "Himachal Pradesh", "capital": "Shimla",
        "largest_city": "Shimla", "region": "North",
        "area_km2": 55673, "population": 6864602,
        "languages": ["Hindi", "Pahari", "Punjabi"],
        "coordinates": {"lat": 31.1048, "lng": 77.1734},
        "description": "Dev Bhoomi — Land of Gods. HP is a mountain paradise of snow peaks, Buddhist monasteries, apple orchards, and ancient temples. Manali and Spiti are playgrounds for the world's boldest travellers.",
        "cultural_tags": ["Mountains", "Buddhism", "Trekking", "Temples", "Apples", "Skiing"],
        "known_for": ["Rohtang Pass", "Spiti Valley", "Shimla Heritage", "Hadimba Temple", "Paragliding Bir Billing"],
        "best_time_to_visit": "March to June / October to February (skiing)", "climate": "Alpine",
        "unesco_sites": ["Great Himalayan National Park"],
        "state_animal": "Snow Leopard", "state_bird": "Western Tragopan", "state_flower": "Pink Rhododendron",
        "neighboring_states": ["Jammu & Kashmir", "Punjab", "Haryana", "Uttarakhand"],
        "interest_tags": ["adventure", "nature", "spiritual", "heritage"]
    },
    {
        "id": "goa", "name": "Goa", "capital": "Panaji",
        "largest_city": "Vasco da Gama", "region": "West",
        "area_km2": 3702, "population": 1458545,
        "languages": ["Konkani", "Marathi", "English", "Portuguese"],
        "coordinates": {"lat": 15.2993, "lng": 74.1240},
        "description": "India's smallest state packs enormous punch — colonial-era Portuguese churches, golden beaches, vibrant nightlife, and a unique Indo-Portuguese cuisine. Goa is where India comes to unwind.",
        "cultural_tags": ["Beaches", "Portuguese Heritage", "Carnival", "Seafood", "Churches", "Nightlife"],
        "known_for": ["Calangute Beach", "Old Goa Churches", "Goa Carnival", "Fish Curry Rice", "Dudhsagar Falls"],
        "best_time_to_visit": "November to February", "climate": "Tropical",
        "unesco_sites": ["Churches and Convents of Goa"],
        "state_animal": "Gaur", "state_bird": "Ruby-throated Yellow Bulbul", "state_flower": "Plumeria",
        "neighboring_states": ["Maharashtra", "Karnataka"],
        "interest_tags": ["nature", "heritage", "adventure", "foodie"]
    },
    {
        "id": "odisha", "name": "Odisha", "capital": "Bhubaneswar",
        "largest_city": "Bhubaneswar", "region": "East",
        "area_km2": 155707, "population": 41974218,
        "languages": ["Odia", "Hindi", "Telugu"],
        "coordinates": {"lat": 20.9517, "lng": 85.0985},
        "description": "Odisha is India's best-kept secret — the Konark Sun Temple, Jagannath Puri, stunning tribal crafts, olive ridley turtle nesting grounds, and Pattachitra folk paintings make it a treasure trove.",
        "cultural_tags": ["Temples", "Tribal Art", "Wildlife", "Classical Dance", "Crafts", "Pilgrimage"],
        "known_for": ["Konark Sun Temple", "Jagannath Temple", "Odissi Dance", "Chilika Lake", "Pattachitra"],
        "best_time_to_visit": "October to March", "climate": "Tropical",
        "unesco_sites": ["Sun Temple Konark"],
        "state_animal": "Sambar Deer", "state_bird": "Indian Roller", "state_flower": "Ashok",
        "neighboring_states": ["West Bengal", "Jharkhand", "Chhattisgarh", "Andhra Pradesh"],
        "interest_tags": ["heritage", "spiritual", "nature", "adventure"]
    },
    {
        "id": "madhya_pradesh", "name": "Madhya Pradesh", "capital": "Bhopal",
        "largest_city": "Indore", "region": "Central",
        "area_km2": 308252, "population": 72626809,
        "languages": ["Hindi", "Bundeli", "Gondi"],
        "coordinates": {"lat": 22.9734, "lng": 78.6569},
        "description": "The Heart of India holds more tiger reserves than any other state, UNESCO World Heritage Sites at Khajuraho and Sanchi, and the ghost city of Mandu. It's India's wild, ancient, spiritual core.",
        "cultural_tags": ["Tigers", "Temples", "Tribal Culture", "Forests", "Ancient Art", "Pilgrimage"],
        "known_for": ["Khajuraho Temples", "Kanha Tiger Reserve", "Sanchi Stupa", "Bandhavgarh", "Orchha"],
        "best_time_to_visit": "October to March", "climate": "Subtropical",
        "unesco_sites": ["Khajuraho Group of Monuments", "Buddhist Monuments at Sanchi", "Rock Shelters of Bhimbetka"],
        "state_animal": "Barasingha", "state_bird": "Indian Paradise Flycatcher", "state_flower": "White Lily",
        "neighboring_states": ["Uttar Pradesh", "Chhattisgarh", "Maharashtra", "Gujarat", "Rajasthan"],
        "interest_tags": ["nature", "heritage", "adventure", "spiritual"]
    },
    {
        "id": "assam", "name": "Assam", "capital": "Dispur",
        "largest_city": "Guwahati", "region": "North-East",
        "area_km2": 78438, "population": 31205576,
        "languages": ["Assamese", "Bengali", "Bodo"],
        "coordinates": {"lat": 26.2006, "lng": 92.9376},
        "description": "Gateway to Northeast India, Assam flows along the Brahmaputra with one-horned rhinos in Kaziranga, the world's finest tea gardens, silk weaving traditions, and the vibrant Bihu festival.",
        "cultural_tags": ["Tea", "Rhinos", "Silk", "Bihu", "Rivers", "Wildlife"],
        "known_for": ["Kaziranga National Park", "Assam Tea", "Muga Silk", "Bihu Dance", "Kamakhya Temple"],
        "best_time_to_visit": "November to April", "climate": "Subtropical",
        "unesco_sites": ["Kaziranga National Park", "Manas Wildlife Sanctuary"],
        "state_animal": "One-Horned Rhinoceros", "state_bird": "White-winged Wood Duck", "state_flower": "Foxtail Orchid",
        "neighboring_states": ["Arunachal Pradesh", "Nagaland", "Manipur", "Mizoram", "Tripura", "Meghalaya", "West Bengal"],
        "interest_tags": ["nature", "adventure", "heritage", "spiritual"]
    },
    {
        "id": "telangana", "name": "Telangana", "capital": "Hyderabad",
        "largest_city": "Hyderabad", "region": "South",
        "area_km2": 112077, "population": 35003674,
        "languages": ["Telugu", "Urdu", "Hindi"],
        "coordinates": {"lat": 18.1124, "lng": 79.0193},
        "description": "Telangana rose as a state in 2014 with Hyderabad as its jewel — a city of Nizami grandeur, fragrant biryani, the Charminar, and India's booming IT corridor.",
        "cultural_tags": ["Nizami Culture", "Biryani", "IT Hub", "Pearls", "Deccan", "Crafts"],
        "known_for": ["Charminar", "Hyderabadi Biryani", "Golconda Fort", "Ramoji Film City", "Warangal Fort"],
        "best_time_to_visit": "October to February", "climate": "Tropical",
        "unesco_sites": ["Kakatiya Rudreshwara (Ramappa) Temple"],
        "state_animal": "Spotted Deer", "state_bird": "Indian Roller", "state_flower": "Tangedu",
        "neighboring_states": ["Maharashtra", "Karnataka", "Andhra Pradesh", "Chhattisgarh", "Odisha"],
        "interest_tags": ["heritage", "foodie", "spiritual", "adventure"]
    },
    {
        "id": "uttarakhand", "name": "Uttarakhand", "capital": "Dehradun",
        "largest_city": "Dehradun", "region": "North",
        "area_km2": 53483, "population": 10086292,
        "languages": ["Hindi", "Garhwali", "Kumaoni"],
        "coordinates": {"lat": 30.0668, "lng": 79.0193},
        "description": "Dev Bhoomi of the Himalayas — Uttarakhand cradles the sources of the Ganga and Yamuna, hosts Char Dham pilgrimage, and offers India's finest white-water rafting, trekking, and yoga at Rishikesh.",
        "cultural_tags": ["Pilgrimage", "Yoga", "Trekking", "Glaciers", "Wildlife", "Temples"],
        "known_for": ["Char Dham Yatra", "Rishikesh Yoga", "Jim Corbett Park", "Valley of Flowers", "Auli Skiing"],
        "best_time_to_visit": "March to June / September to November", "climate": "Alpine",
        "unesco_sites": ["Valley of Flowers National Park", "Nanda Devi National Park"],
        "state_animal": "Alpine Musk Deer", "state_bird": "Himalayan Monal", "state_flower": "Brahma Kamal",
        "neighboring_states": ["Himachal Pradesh", "Uttar Pradesh"],
        "interest_tags": ["spiritual", "adventure", "nature", "heritage"]
    },
    {
        "id": "bihar", "name": "Bihar", "capital": "Patna",
        "largest_city": "Patna", "region": "East",
        "area_km2": 94163, "population": 104099452,
        "languages": ["Hindi", "Maithili", "Bhojpuri"],
        "coordinates": {"lat": 25.0961, "lng": 85.3131},
        "description": "The cradle of Indian civilization — Bihar was home to the Maurya and Gupta empires. The Buddha attained enlightenment at Bodh Gaya. Nalanda University, founded 427 CE, was the ancient world's greatest seat of learning.",
        "cultural_tags": ["Buddhism", "Hinduism", "Ancient History", "Spirituality", "Folk Art", "Chhath Puja"],
        "known_for": ["Bodh Gaya", "Nalanda University", "Mahabodhi Temple", "Chhath Puja", "Madhubani Painting"],
        "best_time_to_visit": "October to March", "climate": "Subtropical",
        "unesco_sites": ["Mahabodhi Temple Complex"],
        "state_animal": "Gaur", "state_bird": "House Sparrow", "state_flower": "Kachnar",
        "neighboring_states": ["Uttar Pradesh", "Jharkhand", "West Bengal"],
        "interest_tags": ["spiritual", "heritage", "foodie"]
    },
    {
        "id": "andhra_pradesh", "name": "Andhra Pradesh", "capital": "Amaravati",
        "largest_city": "Visakhapatnam", "region": "South",
        "area_km2": 162975, "population": 49386799,
        "languages": ["Telugu", "Urdu"],
        "coordinates": {"lat": 15.9129, "lng": 79.7400},
        "description": "AP spans coastal plains and the Eastern Ghats, rich in Buddhist heritage, fiery cuisine, Kuchipudi classical dance, and the holy shrine of Tirupati Balaji — the world's most visited temple.",
        "cultural_tags": ["Buddhism", "Spicy Cuisine", "Kuchipudi", "Temples", "Handlooms", "Coastal"],
        "known_for": ["Tirupati Balaji", "Araku Valley", "Kuchipudi Dance", "Andhra Biryani", "Lepakshi Temple"],
        "best_time_to_visit": "October to February", "climate": "Tropical",
        "unesco_sites": [],
        "state_animal": "Blackbuck", "state_bird": "Rose-ringed Parakeet", "state_flower": "Water Lily",
        "neighboring_states": ["Telangana", "Karnataka", "Tamil Nadu", "Odisha", "Chhattisgarh"],
        "interest_tags": ["spiritual", "heritage", "foodie", "nature"]
    },
    {
        "id": "sikkim", "name": "Sikkim", "capital": "Gangtok",
        "largest_city": "Gangtok", "region": "North-East",
        "area_km2": 7096, "population": 610577,
        "languages": ["Nepali", "Sikkimese", "Lepcha"],
        "coordinates": {"lat": 27.5330, "lng": 88.5122},
        "description": "India's smallest and most pristine state — Kanchenjunga watches over ancient Buddhist monasteries, cardamom forests, and turquoise glacial lakes. India's first fully organic state.",
        "cultural_tags": ["Buddhism", "Monasteries", "Himalayas", "Organic Farming", "Cardamom", "Glaciers"],
        "known_for": ["Kanchenjunga", "Rumtek Monastery", "Gurudongmar Lake", "Yumthang Valley", "Organic State Status"],
        "best_time_to_visit": "March to June / October to December", "climate": "Alpine",
        "unesco_sites": ["Khangchendzonga National Park"],
        "state_animal": "Red Panda", "state_bird": "Blood Pheasant", "state_flower": "Noble Orchid",
        "neighboring_states": ["West Bengal"],
        "interest_tags": ["nature", "adventure", "spiritual", "heritage"]
    },
    {
        "id": "meghalaya", "name": "Meghalaya", "capital": "Shillong",
        "largest_city": "Shillong", "region": "North-East",
        "area_km2": 22429, "population": 2966889,
        "languages": ["Khasi", "Garo", "Bengali", "English"],
        "coordinates": {"lat": 25.4670, "lng": 91.3662},
        "description": "The Abode of Clouds — Meghalaya receives the world's highest rainfall at Mawsynram. Its matrilineal Khasi society, living root bridges grown over centuries, and emerald hills make it utterly unique.",
        "cultural_tags": ["Living Root Bridges", "Caves", "Waterfalls", "Matrilineal Society", "Shillong Rocks", "Hills"],
        "known_for": ["Cherrapunji", "Living Root Bridges", "Mawlynnong Village", "Shillong Music Scene", "Nohkalikai Falls"],
        "best_time_to_visit": "September to May", "climate": "Highland Tropical",
        "unesco_sites": [],
        "state_animal": "Clouded Leopard", "state_bird": "Hill Myna", "state_flower": "Lady Slipper Orchid",
        "neighboring_states": ["Assam"],
        "interest_tags": ["nature", "adventure", "heritage"]
    },
    {
        "id": "nagaland", "name": "Nagaland", "capital": "Kohima",
        "largest_city": "Dimapur", "region": "North-East",
        "area_km2": 16579, "population": 1978502,
        "languages": ["English", "Nagamese", "Various Naga Languages"],
        "coordinates": {"lat": 26.1584, "lng": 94.5624},
        "description": "Land of Festivals — home to 16 major tribes, each with its own language and traditions. The Hornbill Festival in December is the greatest tribal gathering in Asia.",
        "cultural_tags": ["Tribal Culture", "Hornbill Festival", "Warrior Heritage", "Handicrafts", "Churches", "Naga Cuisine"],
        "known_for": ["Hornbill Festival", "Kohima War Cemetery", "Dzukou Valley", "Naga Morich Chilli", "Tribal Villages"],
        "best_time_to_visit": "October to April", "climate": "Highland Subtropical",
        "unesco_sites": [],
        "state_animal": "Mithun", "state_bird": "Blyth's Tragopan", "state_flower": "Rhododendron arboreum",
        "neighboring_states": ["Assam", "Manipur", "Arunachal Pradesh"],
        "interest_tags": ["heritage", "adventure", "nature"]
    },
    {
        "id": "manipur", "name": "Manipur", "capital": "Imphal",
        "largest_city": "Imphal", "region": "North-East",
        "area_km2": 22327, "population": 2855794,
        "languages": ["Meitei (Manipuri)", "English", "Hindi"],
        "coordinates": {"lat": 24.6637, "lng": 93.9063},
        "description": "The Jewel of India's Northeast — Manipur is a land of floating lakes (Loktak), classical Manipuri dance, ancient Meitei culture, and football fanaticism. Its handlooms are among India's most intricate.",
        "cultural_tags": ["Manipuri Dance", "Floating Lake", "Martial Arts", "Handloom", "Football", "Tribal Culture"],
        "known_for": ["Loktak Lake", "Keibul Lamjao Park", "Manipuri Dance", "Imphal War Cemetery", "Ima Keithel Market"],
        "best_time_to_visit": "October to March", "climate": "Subtropical",
        "unesco_sites": [],
        "state_animal": "Sangai (Brow-antlered Deer)", "state_bird": "Mrs. Hume's Pheasant", "state_flower": "Siroi Lily",
        "neighboring_states": ["Nagaland", "Assam", "Mizoram"],
        "interest_tags": ["nature", "heritage", "adventure", "spiritual"]
    },
    {
        "id": "arunachal_pradesh", "name": "Arunachal Pradesh", "capital": "Itanagar",
        "largest_city": "Itanagar", "region": "North-East",
        "area_km2": 83743, "population": 1383727,
        "languages": ["English", "Hindi", "Nyishi", "Bengali"],
        "coordinates": {"lat": 28.2180, "lng": 94.7278},
        "description": "The Land of the Dawn-Lit Mountains — bordering China, Myanmar, and Bhutan. Ancient Buddhist monasteries, over 100 tribes, and largely untouched Himalayan wilderness.",
        "cultural_tags": ["Tribes", "Buddhism", "Himalayan Wilderness", "Dawn", "Monasteries", "Unexplored"],
        "known_for": ["Tawang Monastery", "Ziro Valley", "Namdapha National Park", "Sela Pass", "Adi Tribe"],
        "best_time_to_visit": "October to April", "climate": "Alpine",
        "unesco_sites": [],
        "state_animal": "Gayal (Mithun)", "state_bird": "Great Hornbill", "state_flower": "Foxtail Orchid",
        "neighboring_states": ["Assam", "Nagaland"],
        "interest_tags": ["adventure", "nature", "spiritual", "heritage"]
    },
    {
        "id": "mizoram", "name": "Mizoram", "capital": "Aizawl",
        "largest_city": "Aizawl", "region": "North-East",
        "area_km2": 21081, "population": 1091014,
        "languages": ["Mizo", "English", "Hindi"],
        "coordinates": {"lat": 23.1645, "lng": 92.9376},
        "description": "The Land of Blue Mountains — one of India's most literate states. Known for the Cheraw bamboo dance, bamboo flowering events, and the deeply egalitarian Mizo social code of Tlawmngaihna.",
        "cultural_tags": ["Cheraw Dance", "Bamboo", "Christianity", "Literacy", "Highlands", "Tribal Culture"],
        "known_for": ["Cheraw Dance", "Phawngpui Peak", "Tam Dil Lake", "Mizo Cuisine", "Bamboo Crafts"],
        "best_time_to_visit": "October to March", "climate": "Highland Subtropical",
        "unesco_sites": [],
        "state_animal": "Hoolock Gibbon", "state_bird": "Mrs. Hume's Pheasant", "state_flower": "Red Vanda",
        "neighboring_states": ["Assam", "Manipur", "Tripura"],
        "interest_tags": ["nature", "heritage", "adventure"]
    },
    {
        "id": "tripura", "name": "Tripura", "capital": "Agartala",
        "largest_city": "Agartala", "region": "North-East",
        "area_km2": 10486, "population": 3673917,
        "languages": ["Bengali", "Kokborok", "Hindi"],
        "coordinates": {"lat": 23.9408, "lng": 91.9882},
        "description": "Surrounded by Bangladesh on three sides, Tripura is a mosaic of Bengali culture and indigenous Tripuri tribes. Its Neermahal water palace and bamboo crafts tell its unique story.",
        "cultural_tags": ["Tribal Culture", "Water Palace", "Bamboo Crafts", "Bengali Heritage", "Rubber", "Wildlife"],
        "known_for": ["Neermahal Water Palace", "Ujjayanta Palace", "Tripura Sundari Temple", "Sepahijala Wildlife", "Bamboo Craft"],
        "best_time_to_visit": "September to March", "climate": "Tropical",
        "unesco_sites": [],
        "state_animal": "Phayre's Langur", "state_bird": "Green Imperial Pigeon", "state_flower": "Indian Rose Chestnut",
        "neighboring_states": ["Assam", "Mizoram"],
        "interest_tags": ["heritage", "nature", "adventure"]
    },
    {
        "id": "jharkhand", "name": "Jharkhand", "capital": "Ranchi",
        "largest_city": "Jamshedpur", "region": "East",
        "area_km2": 79716, "population": 32988134,
        "languages": ["Hindi", "Santali", "Bengali"],
        "coordinates": {"lat": 23.6102, "lng": 85.2799},
        "description": "India's mineral heartland. Below its tribal forests lie coal, iron, and uranium. Above ground: spectacular waterfalls, ancient temples, and the vibrant Santhali tribal culture.",
        "cultural_tags": ["Tribal Culture", "Waterfalls", "Minerals", "Forests", "Folk Art", "Steel"],
        "known_for": ["Hundru Falls", "Betla National Park", "Baidyanath Temple", "Jamshedpur Steel City", "Santhali Dance"],
        "best_time_to_visit": "October to March", "climate": "Subtropical",
        "unesco_sites": [],
        "state_animal": "Indian Elephant", "state_bird": "Asian Koel", "state_flower": "Palash",
        "neighboring_states": ["Bihar", "West Bengal", "Odisha", "Chhattisgarh", "Uttar Pradesh"],
        "interest_tags": ["nature", "adventure", "heritage", "spiritual"]
    },
    {
        "id": "chhattisgarh", "name": "Chhattisgarh", "capital": "Raipur",
        "largest_city": "Raipur", "region": "Central",
        "area_km2": 135192, "population": 25545198,
        "languages": ["Hindi", "Chhattisgarhi", "Gondi"],
        "coordinates": {"lat": 21.2787, "lng": 81.8661},
        "description": "India's rice bowl, Chhattisgarh is a deeply forested state with a tribal heart. Bastar's Dussehra festival lasts 75 days — the world's longest. Dense Sal forests hide ancient temples and spectacular waterfalls.",
        "cultural_tags": ["Tribal Culture", "Forests", "Waterfalls", "Ancient Temples", "Rice", "Bastar Art"],
        "known_for": ["Bastar Dussehra", "Chitrakoot Falls", "Indravati Tiger Reserve", "Sirpur Temples", "Kondagaon Crafts"],
        "best_time_to_visit": "October to March", "climate": "Subtropical",
        "unesco_sites": [],
        "state_animal": "Wild Buffalo", "state_bird": "Hill Myna", "state_flower": "Rhynchostylis",
        "neighboring_states": ["Madhya Pradesh", "Maharashtra", "Telangana", "Odisha", "Jharkhand", "Uttar Pradesh"],
        "interest_tags": ["nature", "heritage", "adventure", "spiritual"]
    },
    {
        "id": "haryana", "name": "Haryana", "capital": "Chandigarh",
        "largest_city": "Faridabad", "region": "North",
        "area_km2": 44212, "population": 25351462,
        "languages": ["Hindi", "Haryanvi"],
        "coordinates": {"lat": 29.0588, "lng": 76.0856},
        "description": "Haryana was the site of the Kurukshetra war from the Mahabharata. Today it's known for sports champions, prosperous agriculture, and the heritage of Kurukshetra.",
        "cultural_tags": ["Mahabharata", "Agriculture", "Sports", "Pilgrimage", "Dairy", "Folk Music"],
        "known_for": ["Kurukshetra Heritage", "Sultanpur Bird Sanctuary", "Pinjore Gardens", "Surajkund Mela"],
        "best_time_to_visit": "October to March", "climate": "Subtropical",
        "unesco_sites": [],
        "state_animal": "Blackbuck", "state_bird": "Black Francolin", "state_flower": "Lotus",
        "neighboring_states": ["Punjab", "Himachal Pradesh", "Uttar Pradesh", "Rajasthan"],
        "interest_tags": ["heritage", "spiritual", "nature", "adventure"]
    }
]

def build_states_dataset(output_path):
    for state in STATES_DATA:
        state["slug"] = state["id"]
        state["total_categories"] = {"festivals": 0, "foods": 0, "monuments": 0, "tourist_places": 0}
        state["popularity_score"] = 0.0

    dataset = {
        "meta": {
            "version": "1.0",
            "total_states": len(STATES_DATA),
            "generated_by": "BharatVerse Dataset Builder",
            "description": "Master dataset of all Indian states with full cultural metadata"
        },
        "states": STATES_DATA
    }

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(dataset, f, indent=2, ensure_ascii=False)

    print(f"✅  States dataset: {len(STATES_DATA)} states saved → {output_path}")
    regions = {}
    for s in STATES_DATA:
        regions[s["region"]] = regions.get(s["region"], 0) + 1
    print("\n📊 Region breakdown:")
    for r, c in sorted(regions.items()):
        print(f"   {r}: {c} states")
    print(f"\n🏛️  Total UNESCO sites indexed: {sum(len(s['unesco_sites']) for s in STATES_DATA)}")
    return dataset

if __name__ == "__main__":
    build_states_dataset("../data/raw/states.json")
