import os, sys, json, pickle, warnings
warnings.filterwarnings("ignore")

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.data_loader import load_all_content, model_output_dir
from utils.text_cleaner import build_document_from_item

OUTPUT_DIR = model_output_dir("chatbot_rag")

# Embedding model name — downloads automatically on first run (~80 MB)
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# Maximum characters per chunk (longer texts are split)
MAX_CHUNK_CHARS = 512


# ── Step 1: Build text corpus from all JSON data ──────────────────────────────

def build_corpus(content: dict) -> tuple:
    
    print("\n Building text corpus from all datasets...")
    chunks   = []
    metadata = []

    # States
    for item in content["states"]:
        doc = build_document_from_item(item, "state")
        chunks.append(doc)
        metadata.append({
            "type":     "state",
            "id":       item["id"],
            "name":     item["name"],
            "state_id": item["id"],
        })
        # Also add a short summary chunk for quick QA
        summary = (f"{item['name']} is located in {item['region']} India. "
                   f"Capital: {item['capital']}. "
                   f"Known for: {', '.join(item.get('known_for', [])[:3])}. "
                   f"Best time: {item.get('best_time_to_visit', '')}.")
        chunks.append(summary)
        metadata.append({
            "type":     "state_summary",
            "id":       item["id"] + "_summary",
            "name":     item["name"],
            "state_id": item["id"],
        })

    # Festivals
    for item in content["festivals"]:
        doc = build_document_from_item(item, "festival")
        chunks.append(doc)
        metadata.append({
            "type":     "festival",
            "id":       item["id"],
            "name":     item["name"],
            "state_id": item.get("state_id", ""),
        })

    # Foods
    for item in content["foods"]:
        doc = build_document_from_item(item, "food")
        chunks.append(doc)
        metadata.append({
            "type":     "food",
            "id":       item["id"],
            "name":     item["name"],
            "state_id": item.get("state_id", ""),
        })
        # Short QA chunk
        veg_str = "Vegetarian" if item.get("is_vegetarian") else "Non-vegetarian"
        qa = (f"{item['name']} is a {veg_str} dish from "
              f"{item.get('state_id','').replace('_',' ').title()}. "
              f"Spice level: {item.get('spice_level','')}. "
              f"Price: {item.get('price_range','')}. "
              f"{item.get('description','')[:200]}")
        chunks.append(qa)
        metadata.append({
            "type": "food_qa", "id": item["id"] + "_qa",
            "name": item["name"], "state_id": item.get("state_id", ""),
        })

    # Monuments
    for item in content["monuments"]:
        doc = build_document_from_item(item, "monument")
        chunks.append(doc)
        metadata.append({
            "type":     "monument",
            "id":       item["id"],
            "name":     item["name"],
            "state_id": item.get("state_id", ""),
        })
        qa = (f"{item['name']} is located in {item.get('city','')}, "
              f"{item.get('state_id','').replace('_',' ').title()}. "
              f"Built in {item.get('era','')} by {item.get('built_by','')}. "
              f"Entry: Indians {item.get('entry_fee',{}).get('indian','N/A')}. "
              f"UNESCO: {item.get('unesco', False)}.")
        chunks.append(qa)
        metadata.append({
            "type": "monument_qa", "id": item["id"] + "_qa",
            "name": item["name"], "state_id": item.get("state_id", ""),
        })

    # Tourist places
    for item in content["tourist_places"]:
        doc = build_document_from_item(item, "tourist_place")
        chunks.append(doc)
        metadata.append({
            "type":     "tourist_place",
            "id":       item["id"],
            "name":     item["name"],
            "state_id": item.get("state_id", ""),
        })

    # Add FAQ-style conversational chunks for common questions
    faq_chunks = [
        ("best_beach_india",
         "Best beaches in India include Calangute Beach in Goa, Radhanagar Beach in Andaman, "
         "Varkala in Kerala, Palolem in Goa, and Marina Beach in Chennai (longest urban beach)."),
        ("best_wildlife_india",
         "Best wildlife sanctuaries in India: Kaziranga (rhinos, Assam), "
         "Ranthambore (tigers, Rajasthan), Jim Corbett (tigers, Uttarakhand), "
         "Nagarhole (elephants, Karnataka), Periyar (elephants, Kerala)."),
        ("best_food_india",
         "India's most famous dishes: Hyderabadi Biryani, Butter Chicken, Masala Dosa, "
         "Dal Baati Churma, Kerala Sadhya, Pani Puri, Chettinad Chicken, Vada Pav, "
         "Lucknowi Kebabs, and Mishti Doi."),
        ("best_time_visit_india",
         "Best time to visit most of India is October to March (winter). "
         "Himachal Pradesh and Uttarakhand for trekking: April to June. "
         "Kerala monsoon season (June-September) for scenic beauty. "
         "Rajasthan Desert Festival: January-February. "
         "Onam in Kerala: August-September."),
        ("india_unesco_sites",
         "India has 42 UNESCO World Heritage Sites including Taj Mahal, Ajanta Caves, "
         "Ellora Caves, Khajuraho Temples, Hampi, Konark Sun Temple, "
         "Kaziranga National Park, Sundarbans, Mahabodhi Temple, and Hill Forts of Rajasthan."),
        ("spiritual_india",
         "Spiritual destinations in India: Varanasi (Hinduism), Bodh Gaya (Buddhism), "
         "Amritsar Golden Temple (Sikhism), Char Dham Yatra (Yamunotri, Gangotri, "
         "Kedarnath, Badrinath in Uttarakhand), Tirupati Balaji (Andhra Pradesh), "
         "Shirdi, Kumbh Mela at Prayagraj."),
    ]
    for faq_id, faq_text in faq_chunks:
        chunks.append(faq_text)
        metadata.append({"type": "faq", "id": faq_id, "name": faq_id, "state_id": ""})

    print(f"Total chunks built: {len(chunks)}")
    types_count = {}
    for m in metadata:
        types_count[m["type"]] = types_count.get(m["type"], 0) + 1
    for t, c in sorted(types_count.items()):
        print(f"{t:20s}: {c} chunks")

    return chunks, metadata


# ── Step 2: Generate embeddings ───────────────────────────────────────────────

def generate_embeddings(chunks: list) -> np.ndarray:
    """Encode all text chunks into dense vectors using sentence-transformers."""
    print(f"\n Loading embedding model: {EMBEDDING_MODEL}")
    print(" (This downloads ~80MB on first run — please wait...)")

    try:
        from sentence_transformers import SentenceTransformer
    except ImportError:
        raise ImportError(
            "\n sentence-transformers not installed."
            "\n Run: pip install sentence-transformers"
        )

    model = SentenceTransformer(EMBEDDING_MODEL)
    print(f"Model loaded. Embedding dimension: {model.get_sentence_embedding_dimension()}")

    print(f"\n Encoding {len(chunks)} chunks...")
    print("(This may take 2–5 minutes on CPU)")

    embeddings = model.encode(
        chunks,
        batch_size=64,
        show_progress_bar=True,
        convert_to_numpy=True,
        normalize_embeddings=True,   # L2 normalize for cosine similarity via dot product
    )

    print(f" Embeddings shape: {embeddings.shape}")
    print(f" Memory: {embeddings.nbytes / 1024 / 1024:.1f} MB")
    return embeddings


# ── Step 3: Build FAISS index ─────────────────────────────────────────────────

def build_faiss_index(embeddings: np.ndarray):
    """Build a FAISS flat index for fast nearest-neighbour search."""
    print("\n Building FAISS index...")

    try:
        import faiss
    except ImportError:
        raise ImportError(
            "\n faiss not installed."
            "\n CPU:  pip install faiss-cpu"
            "\n GPU:  pip install faiss-gpu"
        )

    dim = embeddings.shape[1]
    # IndexFlatIP = Inner Product (fast exact search; L2-normalised vectors → cosine similarity)
    index = faiss.IndexFlatIP(dim)
    index.add(embeddings.astype(np.float32))

    print(f"Index type: IndexFlatIP (exact cosine search)")
    print(f"Vectors stored: {index.ntotal}")
    print(f"Dimension: {dim}")

    # Quick search test
    query_vec = embeddings[0:1]
    distances, indices = index.search(query_vec, k=3)
    print(f"Self-retrieval test: nearest indices = {indices[0].tolist()} | "
          f"scores = {[round(float(d),4) for d in distances[0]]}")

    return index


# ── Step 4: Save artifacts ────────────────────────────────────────────────────

def save_artifacts(index, chunks, metadata, embeddings):
    print(f"\n Saving RAG artifacts to: {OUTPUT_DIR}")

    try:
        import faiss
        faiss.write_index(index, os.path.join(OUTPUT_DIR, "faiss_index.bin"))
        print("faiss_index.bin")
    except Exception as e:
        print(f"FAISS save error: {e}")

    with open(os.path.join(OUTPUT_DIR, "corpus_chunks.pkl"), "wb") as f:
        pickle.dump(chunks, f)
    print("corpus_chunks.pkl")

    with open(os.path.join(OUTPUT_DIR, "embeddings_metadata.json"), "w") as f:
        json.dump(metadata, f, indent=2)
    print("embeddings_metadata.json")

    # Save embeddings as numpy array (useful for fine-tuning later)
    np.save(os.path.join(OUTPUT_DIR, "embeddings.npy"), embeddings)
    print("embeddings.npy")

    report = {
        "embedding_model":  EMBEDDING_MODEL,
        "total_chunks":     len(chunks),
        "embedding_dim":    int(embeddings.shape[1]),
        "index_type":       "IndexFlatIP",
        "faiss_vectors":    index.ntotal,
        "memory_mb":        round(embeddings.nbytes / 1024 / 1024, 1),
    }
    with open(os.path.join(OUTPUT_DIR, "model_report.json"), "w") as f:
        json.dump(report, f, indent=2)
    print("model_report.json")


# ── Step 5: Test retrieval ────────────────────────────────────────────────────

def test_retrieval(index, chunks, metadata):
    print("\n Testing RAG retrieval with sample queries...")

    try:
        from sentence_transformers import SentenceTransformer
        import faiss
    except ImportError:
        print(" Skipping test (sentence-transformers not available)")
        return

    model = SentenceTransformer(EMBEDDING_MODEL)

    test_queries = [
        "What is the best food in Maharashtra?",
        "Tell me about the Taj Mahal history",
        "Where can I see tigers in India?",
        "Best time to visit Kerala backwaters",
        "Which festivals are celebrated in Rajasthan?",
    ]

    for query in test_queries:
        q_emb = model.encode([query], normalize_embeddings=True).astype(np.float32)
        distances, indices = index.search(q_emb, k=3)
        top_chunks = [(metadata[i]["name"], metadata[i]["type"], round(float(distances[0][j]),3))
                      for j, i in enumerate(indices[0])]
        print(f"\n   Query: \"{query}\"")
        for name, ctype, score in top_chunks:
            print(f"     → [{score:.3f}] {name} ({ctype})")


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("=" * 65)
    print(" BHARATVERSE — MODEL 3: CHATBOT RAG PIPELINE TRAINING")
    print("=" * 65)

    content              = load_all_content()
    chunks, metadata     = build_corpus(content)
    embeddings           = generate_embeddings(chunks)
    index                = build_faiss_index(embeddings)
    save_artifacts(index, chunks, metadata, embeddings)
    test_retrieval(index, chunks, metadata)

    print(f"\n{'='*65}")
    print(" Chatbot RAG pipeline COMPLETE")
    print(f"  Chunks indexed: {len(chunks)}")
    print(f"  Output: {OUTPUT_DIR}")
    print(f"{'='*65}\n")


if __name__ == "__main__":
    main()
