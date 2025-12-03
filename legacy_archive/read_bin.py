
with open("bouquet_stats_results_v3.txt", "r", encoding="utf-16") as f:
    printing = False
    for line in f:
        if "Results for 2 Jokers" in line:
            printing = True
            print(line.strip())
        elif "Results for 4 Jokers" in line:
            printing = False
        
        if printing and ("Pair" in line or "High Card" in line):
            print(line.strip())
