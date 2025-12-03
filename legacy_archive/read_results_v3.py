
try:
    with open("bouquet_stats_results_v3.txt", "r", encoding="utf-16") as f:
        print(f.read())
except Exception as e:
    try:
        with open("bouquet_stats_results_v3.txt", "r", encoding="utf-8") as f:
            print(f.read())
    except Exception as e2:
        print(f"Error reading: {e}, {e2}")
