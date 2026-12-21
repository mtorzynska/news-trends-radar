import argparse

from ingest.planning import SOURCES, enqueue_range
from ingest.timeutil import parse_time

if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Kolejkowanie pobierania danych historycznych (UTC).")
    p.add_argument("--source", choices=(*SOURCES, "all"), default="all")
    p.add_argument("--start", required=True, help="poczatek, np. 2026-09-01 lub 2026-09-01T06")
    p.add_argument("--end", required=True, help="koniec (bez tej chwili), np. 2026-12-01")
    p.add_argument("--force", action="store_true", help="pobierz ponownie, nawet jesli plik juz jest")
    args = p.parse_args()

    start, end = parse_time(args.start), parse_time(args.end)
    n = enqueue_range(args.source, start, end, args.force)
    print(f"Enqueued {n} tasks for {args.source}: {start:%Y-%m-%d %H:%M} -> {end:%Y-%m-%d %H:%M} UTC")
