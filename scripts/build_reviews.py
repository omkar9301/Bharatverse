"""
BharatVerse — Phase 1 Script 4/4: Synthetic Reviews Dataset Builder
Generates reviews.json with labelled sentiment data for model training.
Creates ~2,000 reviews with Positive / Neutral / Negative labels.
Run: python build_reviews.py
"""

import json, os, random
from itertools import product

random.seed(42)

# ─── Review templates ─────────────────────────────────────────────────────────

POSITIVE_FOOD_TEMPLATES = [
    "The {dish} here is absolutely incredible. {detail}. Will definitely come back!",
    "Never had {dish} this good in my life. {detail}. Highly recommend!",
    "The {dish} was a revelation — {detail}. Pure magic.",
    "Tried {dish} for the first time and it blew my mind. {detail}.",
    "Best {dish} I've eaten on my entire trip. {detail}. Totally worth the wait.",
    "My family loved the {dish}. {detail}. The portions are generous too.",
    "Outstanding {dish}! {detail}. A must-try when in {state}.",
    "The aroma alone when the {dish} arrived was incredible. {detail}.",
    "Authentic, delicious {dish} — {detail}. This is how it should taste!",
    "Went back three times just for the {dish}. {detail}. Addictive!",
]

NEUTRAL_FOOD_TEMPLATES = [
    "The {dish} was decent, nothing extraordinary. {detail}. Would try again.",
    "Average {dish}, not bad but not memorable either. {detail}.",
    "The {dish} was okay. {detail}. Expected more based on the reviews.",
    "Tried the {dish} — it was fine. {detail}. Not life-changing but acceptable.",
    "The {dish} had good flavour but the portion size was small. {detail}.",
    "Service was slow but the {dish} was satisfactory. {detail}.",
    "The {dish} was neither great nor bad. {detail}. Could improve with seasoning.",
    "Middle of the road experience with the {dish}. {detail}. Worth a try once.",
    "The {dish} met expectations but didn't exceed them. {detail}.",
    "Decent {dish} for the price. {detail}. Won't rush back but wouldn't avoid it.",
]

NEGATIVE_FOOD_TEMPLATES = [
    "Disappointed with the {dish}. {detail}. Won't be returning.",
    "The {dish} was way too {problem}. {detail}. Ruined the meal.",
    "Terrible {dish} — {detail}. Not authentic at all.",
    "Overpriced and underwhelming {dish}. {detail}. Not worth it.",
    "The {dish} was cold when it arrived. {detail}. Very disappointing.",
    "Expected much better {dish} for such a famous place. {detail}. Let down.",
    "The {dish} was stale and poorly prepared. {detail}. Avoid this place.",
    "Very bad experience with the {dish}. {detail}. Hygiene also questionable.",
    "The {dish} had no flavour whatsoever. {detail}. Waste of money.",
    "Sadly the {dish} was nothing like what's described online. {detail}.",
]

POSITIVE_MONUMENT_TEMPLATES = [
    "The {monument} is breathtaking. {detail}. A must-visit in {state}!",
    "Visiting {monument} was the highlight of my trip. {detail}. Stunning!",
    "Words cannot describe how magnificent {monument} is. {detail}.",
    "The {monument} exceeded all my expectations. {detail}. Absolutely worth it.",
    "Spent 3 hours at {monument} and it still wasn't enough. {detail}.",
    "The history and architecture of {monument} are awe-inspiring. {detail}.",
    "Came to {monument} for one hour, stayed for four. {detail}. Mind-blowing.",
    "Best thing I've ever seen — {monument}. {detail}. Will visit again.",
    "{monument} at sunrise/sunset is magical. {detail}. Plan accordingly.",
    "Brought my parents to {monument} and they were speechless. {detail}.",
]

NEUTRAL_MONUMENT_TEMPLATES = [
    "The {monument} is impressive but very crowded. {detail}.",
    "Nice visit to {monument}, though not as grand as I expected. {detail}.",
    "The {monument} is worth visiting but the crowds diminish the experience. {detail}.",
    "Good visit to {monument}. {detail}. Entry fee seems high for what you get.",
    "The {monument} is historically significant. {detail}. Audio guide is helpful.",
    "Standard tourist experience at {monument}. {detail}. Go early to avoid crowds.",
    "The {monument} is decent but not India's best. {detail}.",
    "Worth a visit to {monument}, especially if nearby. {detail}. Not a long trip.",
    "Interesting site — {monument}. {detail}. The signage could be better.",
    "The {monument} was good but the maintenance could improve. {detail}.",
]

NEGATIVE_MONUMENT_TEMPLATES = [
    "Overcrowded and poorly maintained — {monument}. {detail}. Very disappointing.",
    "The {monument} experience was ruined by hawkers and touts. {detail}.",
    "Paid high entry fee for {monument} but facilities are pathetic. {detail}.",
    "The {monument} is in terrible condition. {detail}. Needs urgent restoration.",
    "Too many tourists at {monument}, impossible to enjoy. {detail}.",
    "The guide at {monument} was rude and unhelpful. {detail}. Bad experience.",
    "Misleading photos online — {monument} is far less impressive in person. {detail}.",
    "Dirty surroundings at {monument} spoilt the visit. {detail}.",
    "The {monument} is overrated. {detail}. Not worth the long journey.",
    "Garbage everywhere around {monument}. {detail}. Shameful for a heritage site.",
]

# ─── Details / colour text ─────────────────────────────────────────────────────

FOOD_POSITIVE_DETAILS = [
    "The spices were perfectly balanced", "Fresh ingredients made all the difference",
    "The chef clearly knows traditional techniques", "The texture was exactly right",
    "The gravy was rich and flavourful", "Every bite was a burst of flavour",
    "The aroma filled the entire table", "Freshly made with love",
    "The sweetness was perfectly balanced with the spice", "Nothing artificial — pure home cooking taste",
]

FOOD_NEUTRAL_DETAILS = [
    "The spice level was a bit off", "Service was slow but polite",
    "The portion size was adequate", "Nothing particularly memorable",
    "Similar to other places I've tried", "The price was reasonable",
    "The presentation could be better", "Slightly overcooked but edible",
]

FOOD_NEGATIVE_DETAILS = [
    "The spices were completely wrong", "Tasted nothing like authentic preparation",
    "The oil content was excessive", "The ingredients seemed stale",
    "Service was rude on top of bad food", "Felt cheated for the price paid",
    "The dish was cold and poorly reheated", "Would not recommend to anyone",
]

MONUMENT_POSITIVE_DETAILS = [
    "The craftsmanship is unbelievable", "The history here is palpable",
    "Early morning visit was very peaceful", "The guide was extremely knowledgeable",
    "The photography opportunities are endless", "The scale is hard to comprehend",
    "Every detail tells a story", "The preservation is excellent",
    "The evening light brings it to life", "Even better than the pictures",
]

MONUMENT_NEUTRAL_DETAILS = [
    "Too many tour groups around", "The information boards need updating",
    "Reached early to beat the crowd", "The cafe inside is overpriced",
    "Photography rules were confusing", "Parking was a nightmare",
    "The audio guide was passable", "Facilities need improvement",
]

MONUMENT_NEGATIVE_DETAILS = [
    "Hawkers won't leave you alone", "The entry price doesn't match the upkeep",
    "Extremely dirty surroundings", "No proper seating or shade available",
    "Guide demanded extra money mid-tour", "The site is in desperate need of restoration",
    "Long queues with no shade or water", "Saw tourists littering everywhere",
]

FOOD_PROBLEMS = ["oily", "salty", "bland", "spicy", "cold", "overcooked", "stale", "sweet"]

ITEMS_FOR_REVIEW = [
    # (entity_type, entity_id, entity_name, state_id)
    ("food", "vada_pav", "Vada Pav", "maharashtra"),
    ("food", "misal_pav", "Misal Pav", "maharashtra"),
    ("food", "dal_baati_churma", "Dal Baati Churma", "rajasthan"),
    ("food", "laal_maas", "Laal Maas", "rajasthan"),
    ("food", "kerala_sadhya", "Kerala Sadhya", "kerala"),
    ("food", "fish_molee", "Fish Molee", "kerala"),
    ("food", "puttu_kadala", "Puttu & Kadala", "kerala"),
    ("food", "chettinad_chicken", "Chettinad Chicken", "tamil_nadu"),
    ("food", "idli_sambar", "Idli Sambar", "tamil_nadu"),
    ("food", "dosa", "Masala Dosa", "tamil_nadu"),
    ("food", "dhokla", "Khaman Dhokla", "gujarat"),
    ("food", "hilsa_mustard", "Shorshe Ilish", "west_bengal"),
    ("food", "mishti_doi", "Mishti Doi", "west_bengal"),
    ("food", "lucknowi_biryani", "Lucknowi Biryani", "uttar_pradesh"),
    ("food", "tunday_kebab", "Tunday Kebab", "uttar_pradesh"),
    ("food", "butter_chicken", "Butter Chicken", "punjab"),
    ("food", "amritsari_kulcha", "Amritsari Kulcha", "punjab"),
    ("food", "hyderabadi_biryani", "Hyderabadi Biryani", "telangana"),
    ("food", "bisi_bele_bath", "Bisi Bele Bath", "karnataka"),
    ("food", "smoked_pork_axone", "Smoked Pork with Axone", "nagaland"),
    ("food", "poha_jalebi", "Indori Poha with Jalebi", "madhya_pradesh"),
    ("food", "dalma", "Dalma", "odisha"),
    ("monument", "taj_mahal", "Taj Mahal", "uttar_pradesh"),
    ("monument", "agra_fort", "Agra Fort", "uttar_pradesh"),
    ("monument", "varanasi_ghats", "Varanasi Ghats", "uttar_pradesh"),
    ("monument", "mehrangarh_fort", "Mehrangarh Fort", "rajasthan"),
    ("monument", "hawa_mahal", "Hawa Mahal", "rajasthan"),
    ("monument", "amber_fort", "Amber Fort", "rajasthan"),
    ("monument", "ajanta_caves", "Ajanta Caves", "maharashtra"),
    ("monument", "ellora_caves", "Ellora Caves", "maharashtra"),
    ("monument", "meenakshi_temple", "Meenakshi Temple", "tamil_nadu"),
    ("monument", "hampi", "Hampi Ruins", "karnataka"),
    ("monument", "mysore_palace", "Mysore Palace", "karnataka"),
    ("monument", "konark_sun_temple", "Konark Sun Temple", "odisha"),
    ("monument", "khajuraho", "Khajuraho Temples", "madhya_pradesh"),
    ("monument", "charminar", "Charminar", "telangana"),
    ("monument", "golden_temple", "Golden Temple", "punjab"),
    ("monument", "mahabodhi_temple", "Mahabodhi Temple", "bihar"),
    ("monument", "victoria_memorial", "Victoria Memorial", "west_bengal"),
]

REVIEWER_NAMES = [
    "Arjun Sharma", "Priya Nair", "Rohan Verma", "Sneha Iyer", "Amit Patel",
    "Deepika Menon", "Karthik Rajan", "Anita Singh", "Rajesh Kumar", "Divya Pillai",
    "Vikram Malhotra", "Meera Krishnan", "Suresh Babu", "Kavita Desai", "Rahul Gupta",
    "Sunita Joshi", "Manish Tiwari", "Pooja Bhat", "Anil Kapoor", "Rekha Nambiar",
    "Abhishek Rao", "Lakshmi Subramaniam", "Sanjay Dubey", "Nisha Agarwal",
    "Tom Harrison", "Sarah Chen", "Michael Brown", "Emma Wilson", "Yuki Tanaka",
    "James Park", "Maria Rodriguez", "Ahmed Hassan", "Sophie Laurent",
]


def generate_review(entity_type, entity_id, entity_name, state_id, review_id):
    """Generate a single synthetic review with sentiment label."""
    sentiment_weights = [0.60, 0.25, 0.15]  # Positive, Neutral, Negative
    sentiment = random.choices(["positive", "neutral", "negative"], weights=sentiment_weights)[0]

    if entity_type == "food":
        dish = entity_name
        state = state_id.replace("_", " ").title()
        if sentiment == "positive":
            template = random.choice(POSITIVE_FOOD_TEMPLATES)
            detail = random.choice(FOOD_POSITIVE_DETAILS)
            text = template.format(dish=dish, detail=detail, state=state)
            rating = random.randint(4, 5)
        elif sentiment == "neutral":
            template = random.choice(NEUTRAL_FOOD_TEMPLATES)
            detail = random.choice(FOOD_NEUTRAL_DETAILS)
            text = template.format(dish=dish, detail=detail)
            rating = random.randint(3, 4)
        else:
            template = random.choice(NEGATIVE_FOOD_TEMPLATES)
            detail = random.choice(FOOD_NEGATIVE_DETAILS)
            problem = random.choice(FOOD_PROBLEMS)
            text = template.format(dish=dish, detail=detail, problem=problem)
            rating = random.randint(1, 2)
    else:
        monument = entity_name
        state = state_id.replace("_", " ").title()
        if sentiment == "positive":
            template = random.choice(POSITIVE_MONUMENT_TEMPLATES)
            detail = random.choice(MONUMENT_POSITIVE_DETAILS)
            text = template.format(monument=monument, detail=detail, state=state)
            rating = random.randint(4, 5)
        elif sentiment == "neutral":
            template = random.choice(NEUTRAL_MONUMENT_TEMPLATES)
            detail = random.choice(MONUMENT_NEUTRAL_DETAILS)
            text = template.format(monument=monument, detail=detail)
            rating = random.randint(3, 4)
        else:
            template = random.choice(NEGATIVE_MONUMENT_TEMPLATES)
            detail = random.choice(MONUMENT_NEGATIVE_DETAILS)
            text = template.format(monument=monument, detail=detail)
            rating = random.randint(1, 2)

    months = ["January", "February", "March", "April", "May", "June",
              "July", "August", "September", "October", "November", "December"]
    year = random.choice([2022, 2023, 2024, 2025])
    month = random.choice(months)

    return {
        "review_id": f"rev_{review_id:05d}",
        "entity_type": entity_type,
        "entity_id": entity_id,
        "entity_name": entity_name,
        "state_id": state_id,
        "reviewer_name": random.choice(REVIEWER_NAMES),
        "rating": rating,
        "review_text": text,
        "sentiment_label": sentiment,
        "visit_month": month,
        "visit_year": year,
        "helpful_votes": random.randint(0, 45),
        "verified_visit": random.choice([True, True, True, False]),
    }


def build_reviews_dataset(output_path, num_reviews_per_entity=50):
    reviews = []
    review_id = 1

    for entity_type, entity_id, entity_name, state_id in ITEMS_FOR_REVIEW:
        for _ in range(num_reviews_per_entity):
            review = generate_review(entity_type, entity_id, entity_name, state_id, review_id)
            reviews.append(review)
            review_id += 1

    random.shuffle(reviews)

    # Compute stats
    sentiments = {"positive": 0, "neutral": 0, "negative": 0}
    for r in reviews:
        sentiments[r["sentiment_label"]] += 1

    dataset = {
        "meta": {
            "version": "1.0",
            "total_reviews": len(reviews),
            "entities_covered": len(ITEMS_FOR_REVIEW),
            "sentiment_distribution": sentiments,
            "purpose": "Sentiment analysis model training data for BharatVerse",
            "note": "Synthetic dataset — for model training only. Not real user reviews."
        },
        "reviews": reviews
    }

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(dataset, f, indent=2, ensure_ascii=False)

    total = len(reviews)
    print(f"✅  Reviews dataset: {total} reviews → {output_path}")
    print(f"\n📊 Sentiment distribution:")
    for s, c in sentiments.items():
        pct = c / total * 100
        print(f"   {s.capitalize():10s}: {c:5d} ({pct:.1f}%)")

    # Also export as flat CSV for sklearn training
    csv_path = output_path.replace(".json", ".csv")
    with open(csv_path, "w", encoding="utf-8") as f:
        f.write("review_id,entity_type,entity_id,state_id,rating,review_text,sentiment_label\n")
        for r in reviews:
            text_clean = r["review_text"].replace('"', "'").replace("\n", " ")
            f.write(f'{r["review_id"]},{r["entity_type"]},{r["entity_id"]},{r["state_id"]},'
                    f'{r["rating"]},"{text_clean}",{r["sentiment_label"]}\n')
    print(f"✅  CSV export for sklearn: {csv_path}")
    return dataset


if __name__ == "__main__":
    build_reviews_dataset("../data/raw/reviews.json", num_reviews_per_entity=50)
