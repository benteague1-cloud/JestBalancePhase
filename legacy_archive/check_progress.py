
import os

try:
    with open("bouquet_stats_final.txt", "rb") as f:
        try:
            f.seek(-200, os.SEEK_END)
            print(f.read().decode("utf-16"))
        except:
            try:
                f.seek(-200, os.SEEK_END)
                print(f.read().decode("utf-8", errors="ignore"))
            except:
                print("File too short or error reading.")
except FileNotFoundError:
    print("File not found.")
