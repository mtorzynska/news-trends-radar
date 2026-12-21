# podsumowanie magazynu: ile pobrano, ile zapisano
from ingest import storage

PREFIXES = ["pageviews/", "edits/", "gdelt/english/", "gdelt/translation/"]


def summarize(prefix):
    s = {"files": 0, "bytes_in": 0, "stored": 0, "lines_in": 0, "lines_out": 0, "first": None, "last": None}
    for obj in storage.list_keys(prefix):
        meta, size = storage.get_meta(obj.object_name)
        s["files"] += 1
        s["stored"] += size
        s["bytes_in"] += int(meta.get("bytes-in", 0))
        s["lines_in"] += int(meta.get("lines-in", 0))
        s["lines_out"] += int(meta.get("lines-out", 0))
        name = obj.object_name
        s["first"] = name if s["first"] is None else min(s["first"], name)
        s["last"] = name if s["last"] is None else max(s["last"], name)
    return s


if __name__ == "__main__":
    header = f"{'source':<20}{'files':>8}{'downloaded MB':>15}{'stored MB':>12}{'rows in':>14}{'rows kept':>12}"
    print(header)
    print("-" * len(header))
    total_in = total_stored = 0
    for prefix in PREFIXES:
        s = summarize(prefix)
        total_in += s["bytes_in"]
        total_stored += s["stored"]
        print(f"{prefix:<20}{s['files']:>8}{s['bytes_in'] / 1e6:>15.1f}{s['stored'] / 1e6:>12.1f}"
              f"{s['lines_in']:>14}{s['lines_out']:>12}")
        if s["files"]:
            print(f"  {s['first']}\n  {s['last']}")
    print("-" * len(header))
    print(f"{'total':<20}{'':>8}{total_in / 1e6:>15.1f}{total_stored / 1e6:>12.1f}")
