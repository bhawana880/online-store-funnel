"""Make data/store_data.zip from the full Kaggle download (data/archive.zip).

The full download is 300 MB, mostly product details this project does not use. This keeps
every event, and only the "available" (in stock) records from the product details.
You only need this script if you start from the Kaggle file.
"""
import io
import zipfile

SOURCE, OUTPUT = "data/archive.zip", "data/store_data.zip"

with zipfile.ZipFile(SOURCE) as src, zipfile.ZipFile(OUTPUT, "w", zipfile.ZIP_DEFLATED) as out:
    out.writestr("events.csv", src.read("events.csv"))
    kept = ["timestamp,itemid,available\n"]
    for part in ("item_properties_part1.csv", "item_properties_part2.csv"):
        with io.TextIOWrapper(src.open(part), encoding="utf-8", newline="\n") as lines:
            for line in lines:
                if ",available," in line:
                    timestamp, item, _, value = line.rstrip("\r\n").split(",")
                    kept.append(f"{timestamp},{item},{value}\n")
    out.writestr("availability.csv", "".join(kept))
print(f"{OUTPUT}: {len(kept) - 1:,} stock records kept")
