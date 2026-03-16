"""
BharatVerse — test_api.py
Quick smoke-test for all API endpoints.
Run AFTER starting Flask: python run.py

Usage:
    python test_api.py
    python test_api.py --base http://localhost:5000
"""

import sys, argparse
import requests

parser = argparse.ArgumentParser()
parser.add_argument("--base", default="http://127.0.0.1:5000")
args, _ = parser.parse_known_args()
BASE = args.base.rstrip("/")

PASS = "✅"
FAIL = "❌"
WARN = "⚠️ "

results = []

def test(label, method, path, json_body=None, params=None, expect_status=200):
    url = f"{BASE}{path}"
    try:
        if method == "GET":
            r = requests.get(url, params=params, timeout=30)
        else:
            r = requests.post(url, json=json_body, timeout=30)

        ok = r.status_code == expect_status
        try:
            body = r.json()
            success = body.get("success", False)
        except Exception:
            success = False

        status = PASS if ok and success else FAIL
        results.append((status, label, r.status_code))
        print(f"  {status}  [{r.status_code}]  {label}")

        if not ok or not success:
            print(f"        Response: {r.text[:200]}")
        return body if ok else None

    except requests.exceptions.ConnectionError:
        results.append((FAIL, label, "CONN_ERR"))
        print(f"  {FAIL}  [ERR]   {label}  — Flask not running at {BASE}")
        return None
    except Exception as e:
        results.append((FAIL, label, str(e)))
        print(f"  {FAIL}  [ERR]   {label}  — {e}")
        return None


print(f"\n{'='*60}")
print(f"  BharatVerse API Smoke Tests  |  {BASE}")
print(f"{'='*60}\n")

# ── Health ────────────────────────────────────────────────────────────────────
print("── Health & Status ─────────────────────")
test("Health check",          "GET", "/api/health")

# ── States ───────────────────────────────────────────────────────────────────
print("\n── States API ──────────────────────────")
r = test("All states",                "GET", "/api/states/")
if r:
    count = r.get("data",{}).get("total", 0)
    print(f"        → {count} states loaded")

test("State detail (Maharashtra)",    "GET", "/api/states/maharashtra")
test("State detail (invalid)",        "GET", "/api/states/fake_state_xyz", expect_status=404)
test("State foods",                   "GET", "/api/states/maharashtra/foods")
test("State foods (veg only)",        "GET", "/api/states/kerala/foods", params={"veg":"true"})
test("State monuments",               "GET", "/api/states/rajasthan/monuments")
test("State monuments (UNESCO only)", "GET", "/api/states/uttar_pradesh/monuments", params={"unesco":"true"})
test("State festivals",               "GET", "/api/states/west_bengal/festivals")
test("State tourist places",          "GET", "/api/states/himachal_pradesh/tourist")
test("State recommendations",         "GET", "/api/states/maharashtra/recommend")

# ── Individual items ──────────────────────────────────────────────────────────
print("\n── Item Detail API ─────────────────────")
test("Food detail",           "GET", "/api/states/food/vada_pav")
test("Monument detail",       "GET", "/api/states/monument/taj_mahal")
test("Festival detail",       "GET", "/api/states/festival/ganesh_chaturthi")
test("Tourist place detail",  "GET", "/api/states/tourist/spiti_valley")

# ── Search ────────────────────────────────────────────────────────────────────
print("\n── Search & Discovery ──────────────────")
r = test("Search: 'biryani'",          "GET", "/api/search", params={"q":"biryani"})
if r:
    total = r.get("data",{}).get("total", 0)
    print(f"        → {total} results")

test("Search: 'Rajasthan fort'",       "GET", "/api/search", params={"q":"rajasthan fort"})
test("Search: empty query",            "GET", "/api/search", expect_status=400)
test("Trending states",                "GET", "/api/trending")
test("Autocomplete: 'mum'",           "GET", "/api/suggest",  params={"q":"mum"})
test("Autocomplete: 'ker'",           "GET", "/api/suggest",  params={"q":"ker"})

# ── Recommendations ───────────────────────────────────────────────────────────
print("\n── Recommendation Engine ───────────────")
test("Interest: heritage",    "GET",  "/api/recommend/interest",      params={"tag":"heritage"})
test("Interest: foodie",      "GET",  "/api/recommend/interest",      params={"tag":"foodie"})
test("Interest: invalid",     "GET",  "/api/recommend/interest",      params={"tag":"xyz"}, expect_status=400)
test("Similar state",         "GET",  "/api/recommend/similar",       params={"type":"state","id":"maharashtra"})
test("Similar food",          "GET",  "/api/recommend/similar",       params={"type":"food","id":"hyderabadi_biryani"})
test("Similar monument",      "GET",  "/api/recommend/similar",       params={"type":"monument","id":"hampi"})
test("Personalized recs",     "POST", "/api/recommend/personalized",
     json_body={"interests":["heritage","foodie"],"viewed_states":["maharashtra"]})

# ── Sentiment ─────────────────────────────────────────────────────────────────
print("\n── Sentiment Analysis ──────────────────")
r = test("Sentiment positive",  "POST", "/api/sentiment",
         json_body={"text": "The Taj Mahal is absolutely breathtaking and magnificent!"})
if r:
    label = r.get("data",{}).get("label","?")
    conf  = r.get("data",{}).get("confidence","?")
    print(f"        → label={label}, confidence={conf}")

r = test("Sentiment negative",  "POST", "/api/sentiment",
         json_body={"text": "Terrible experience, overcrowded and dirty. Very disappointing."})
if r:
    print(f"        → label={r.get('data',{}).get('label','?')}")

test("Sentiment neutral",       "POST", "/api/sentiment",
     json_body={"text": "The food was okay, nothing special."})
test("Sentiment empty",         "POST", "/api/sentiment",
     json_body={"text": ""}, expect_status=400)

test("Batch sentiment",         "POST", "/api/sentiment/batch",
     json_body={"reviews": [
         {"review_text": "Amazing place!", "rating": 5},
         {"review_text": "Not worth it.",  "rating": 2},
     ]})

# ── Review submission ─────────────────────────────────────────────────────────
print("\n── Review Submission ───────────────────")
test("Submit review",           "POST", "/api/review",
     json_body={
         "entity_id":    "taj_mahal",
         "entity_type":  "monument",
         "review_text":  "Absolutely stunning! One of the best experiences of my life.",
         "rating":       5,
         "reviewer_name": "Test User",
     }, expect_status=201)

# ── Chatbot ───────────────────────────────────────────────────────────────────
print("\n── Chatbot API ─────────────────────────")
r = test("Chat: food query",     "POST", "/api/chat/message",
         json_body={"message": "What is the best food in Maharashtra?"})
if r:
    ans = r.get("data",{}).get("answer","")[:80]
    prv = r.get("data",{}).get("provider","")
    print(f"        → [{prv}] {ans}...")

test("Chat: monument query",     "POST", "/api/chat/message",
     json_body={"message": "Tell me about the Taj Mahal", "state_context": "uttar_pradesh"})
test("Chat suggestions (state)", "GET",  "/api/chat/suggestions", params={"state":"rajasthan"})
test("Chat suggestions (home)",  "GET",  "/api/chat/suggestions", params={"page":"home"})
test("Chat empty message",       "POST", "/api/chat/message",
     json_body={"message": ""}, expect_status=400)

# ── Summary ───────────────────────────────────────────────────────────────────
print(f"\n{'='*60}")
passed = sum(1 for s,_,_ in results if s == PASS)
failed = sum(1 for s,_,_ in results if s == FAIL)
total  = len(results)
print(f"  Results: {passed}/{total} passed  |  {failed} failed")
if failed == 0:
    print("  🎉  All API tests passed! Ready for Phase 4 (Frontend)")
else:
    failed_tests = [label for s, label, _ in results if s == FAIL]
    print(f"  ⚠️   Failed: {failed_tests}")
print(f"{'='*60}\n")
