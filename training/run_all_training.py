import os, sys, time, argparse, traceback

# Pretty terminal output
try:
    from colorama import Fore, Style, init
    init(autoreset=True)
    def green(s):  return Fore.GREEN  + s + Style.RESET_ALL
    def red(s):    return Fore.RED    + s + Style.RESET_ALL
    def yellow(s): return Fore.YELLOW + s + Style.RESET_ALL
    def cyan(s):   return Fore.CYAN   + s + Style.RESET_ALL
    def bold(s):   return Style.BRIGHT + s + Style.RESET_ALL
except ImportError:
    def green(s):  return s
    def red(s):    return s
    def yellow(s): return s
    def cyan(s):   return s
    def bold(s):   return s

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def check_prerequisites():
    """Check that Phase 1 data exists before starting."""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    raw_dir  = os.path.join(base_dir, "data", "raw")
    required = ["states.json", "festivals.json", "foods.json",
                "monuments.json", "tourist_places.json", "reviews.csv"]

    print(bold("\n Checking prerequisites..."))
    all_ok = True
    for f in required:
        path = os.path.join(raw_dir, f)
        if os.path.exists(path):
            size_kb = os.path.getsize(path) // 1024
            print(f"   {green('OK')}  {f:<30s} ({size_kb} KB)")
        else:
            print(f"   {red('NOT')}  {f:<30s} NOT FOUND")
            all_ok = False

    if not all_ok:
        print(red("\n  Missing data files! Run Phase 1 first:"))
        print("     cd bharatverse/scripts")
        print("     python run_phase1.py")
        sys.exit(1)

    print(green("\n   All data files present. Proceeding..."))


def check_packages():
    """Warn about missing optional packages."""
    print(bold("\n Checking Python packages..."))
    packages = {
        "sklearn":              ("scikit-learn",       True),
        "pandas":               ("pandas",             True),
        "numpy":                ("numpy",              True),
        "vaderSentiment":       ("vaderSentiment",     False),
        "sentence_transformers":("sentence-transformers", False),
        "faiss":                ("faiss-cpu",          False),
        "joblib":               ("joblib",             True),
    }
    missing_required = []
    for module, (pkg, required) in packages.items():
        try:
            __import__(module)
            print(f"   {green('OK')}  {pkg}")
        except ImportError:
            label = red("REQUIRED") if required else yellow("optional")
            print(f"   {red('NOT')}  {pkg:<30s} [{label}]")
            if required:
                missing_required.append(pkg)

    if missing_required:
        print(red(f"\n Missing required packages: {missing_required}"))
        print(f"   Run: pip install {' '.join(missing_required)}")
        sys.exit(1)


def run_model(name: str, module_name: str) -> dict:
    """Run a single training module and return timing + status."""
    print(bold(f"\n{'='*65}"))
    print(bold(f"  STARTING: {name}"))
    print(bold(f"{'='*65}"))

    start = time.time()
    try:
        mod = __import__(module_name)
        mod.main()
        elapsed = time.time() - start
        return {"status": "success", "time_s": round(elapsed, 1)}
    except Exception as e:
        elapsed = time.time() - start
        print(red(f"\n {name} FAILED after {elapsed:.1f}s"))
        print(red(f"  Error: {e}"))
        traceback.print_exc()
        return {"status": "failed", "time_s": round(elapsed, 1), "error": str(e)}


def print_final_summary(results: dict, total_time: float):
    print(bold(f"\n{'='*65}"))
    print(bold("  BHARATVERSE PHASE 2 — TRAINING SUMMARY"))
    print(bold(f"{'='*65}"))

    for name, info in results.items():
        status = green("SUCCESS") if info["status"] == "success" else red("FAILED")
        print(f"  {status}  {name:<35s} ({info['time_s']}s)")
        if info.get("error"):
            print(f"         {red(info['error'][:70])}")

    print(f"\n  Total training time: {total_time:.1f}s ({total_time/60:.1f} min)")

    all_ok = all(v["status"] == "success" for v in results.values())
    if all_ok:
        print(green("\n All models trained successfully!"))
        
    else:
        failed = [k for k, v in results.items() if v["status"] != "success"]
        print(yellow(f"\n {len(failed)} model(s) failed: {failed}"))
        print("Check errors above and re-run individual scripts.")

    print(bold(f"{'='*65}\n"))


def main():
    parser = argparse.ArgumentParser(description="BharatVerse Phase 2 Training Runner")
    parser.add_argument("--only",  type=str, help="Train only: sentiment | recommender | rag")
    parser.add_argument("--skip",  type=str, help="Skip one: sentiment | recommender | rag")
    args = parser.parse_args()

    check_prerequisites()
    check_packages()

    models = [
        ("Sentiment Analysis (Model 1)",          "train_sentiment"),
        ("Recommendation Engine (Model 2)",        "train_recommender"),
        ("Chatbot RAG Pipeline (Model 3)",         "train_chatbot_rag"),
    ]

    # Filter based on --only / --skip
    if args.only:
        tag_map = {"sentiment": 0, "recommender": 1, "rag": 2}
        idx = tag_map.get(args.only)
        if idx is None:
            print(red(f"Unknown model: {args.only}. Use: sentiment | recommender | rag"))
            sys.exit(1)
        models = [models[idx]]
        print(yellow(f"\n Training only: {models[0][0]}"))

    if args.skip:
        tag_map = {"sentiment": 0, "recommender": 1, "rag": 2}
        idx = tag_map.get(args.skip)
        if idx is not None:
            skipped = models.pop(idx)
            print(yellow(f"\n Skipping: {skipped[0]}"))

    total_start = time.time()
    results = {}

    for name, module in models:
        result = run_model(name, module)
        results[name] = result
        if result["status"] == "failed":
            print(yellow(f"\n Continuing with next model despite failure..."))

    print_final_summary(results, time.time() - total_start)


if __name__ == "__main__":
    main()
