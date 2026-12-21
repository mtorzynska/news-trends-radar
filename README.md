# news-trends-radar

Przewidywanie, które artykuły polskiej Wikipedii w ciągu najbliższych 24 godzin zanotują duży wzrost odsłon.
Dane: godzinowe odsłony i edycje Wikipedii oraz wzmianki w mediach z GDELT. Opis źródeł i licencji: [DATA.md](DATA.md).

## Lab 8 — rozproszone pozyskiwanie danych

```
Wikimedia / GDELT --HTTP--> workery Celery --> magazyn S3 (RustFS)
                                 ^
          celery beat co 15 min / backfill.py  --(Redis)--
```

- **Workery Celery** pobierają dane równolegle, każde źródło ma swoją kolejkę:

  | Kolejka | Zadanie | Workery |
  |---|---|---|
  | `dumps` | `fetch_pageviews(godzina)` — plik odsłon, filtrowany w locie do plwiki | 3 × 1 (limit serwera: 3 połączenia na IP) |
  | `wikiapi` | `fetch_edits(godzina)` — edycje artykułów z API | 1 × 1 |
  | `gdelt` | `fetch_gkg(slot, strumień)` — plik GKG, tylko potrzebne kolumny | 2 × 2 |
  | `default` | `enqueue_recent()` — kolejkuje ostatnie godziny | 1 × 1 |

- **Wspólny magazyn:** RustFS (zgodny z S3; obraz MinIO nie jest już publikowany na Docker Hubie, kod działa z obydwoma). Bucket `raw`.
- **Idempotencja:** zadanie pomija plik, który już jest w magazynie, więc ten sam zakres można kolejkować wielokrotnie.
  Brak pliku u źródła (jeszcze nieopublikowany) to status `missing`; kolejne uruchomienie go dociągnie.
- **Błędy sieci:** automatyczne ponawianie z rosnącym odstępem (do 5 prób).
- Każdy zapisany plik ma w metadanych liczbę pobranych bajtów i wierszy przed i po filtrowaniu.

## Uruchomienie

```bash
cp .env.example .env    # uzupelnij CONTACT
docker compose up -d --build
docker compose ps
```

- Flower (workery i zadania): http://localhost:5555
- Konsola magazynu: http://localhost:9001 (login i hasło z `.env`, domyślnie `rustfsadmin`)

Od razu po starcie `beat` co 15 minut kolejkuje ostatnie 6 godzin (`RECENT_HOURS`).

### Dane historyczne

```bash
# jeden dzien wszystkich zrodel, na probe
docker compose run --rm client python -m scripts.backfill --start 2026-12-01 --end 2026-12-02

# wybrane zrodlo i dluzszy zakres
docker compose run --rm client python -m scripts.backfill --source pageviews --start 2026-09-01 --end 2026-12-01
```

Orientacyjnie: plik odsłon (~50 MB) pobiera się od ok. 25 s do 1,5 min, zależnie od łącza.
Miesiąc (~730 plików) na 3 workerach to ok. 6–7 h, 3 miesiące ok. 20 h, dlatego backfill warto puścić wcześnie i zostawić w tle.
Workerów `dumps` nie należy skalować powyżej 3 na jednym adresie IP.

### Podgląd postępu

```bash
# podsumowanie magazynu: pliki, MB pobrane vs zapisane, wiersze
docker compose run --rm client python -m scripts.stats

# logi workerow
docker compose logs -f worker-dumps
docker compose logs worker-gdelt | grep "GDELT"

# zmiana liczby workerow w locie
docker compose up -d --scale worker-gdelt=4
```

### Testy

```bash
pip install -r requirements-dev.txt
python -m pytest
```

## Konfiguracja (`.env`)

| Zmienna | Domyślnie | Znaczenie |
|---|---|---|
| `CONTACT` | — | kontakt w User-Agencie (wymagany przez Wikimedię) |
| `WIKI` | `pl` | język Wikipedii |
| `GDELT_FEEDS` | `english,translation` | strumienie GDELT |
| `GDELT_LANGS` | `pol` | języki źródeł ze strumienia `translation` (`all` = bez filtra) |
| `RECENT_HOURS` | `6` | ile ostatnich godzin kolejkuje `beat` |
| `S3_ACCESS_KEY`, `S3_SECRET_KEY`, `S3_BUCKET` | `rustfsadmin`, `rustfsadmin`, `raw` | magazyn |

## Struktura

```
ingest/
  celery_app.py   # Celery, kolejki, harmonogram beat
  tasks.py        # zadania pobierajace
  wiki.py         # pageviews i API Wikipedii: adresy, filtrowanie, parsowanie
  gdelt.py        # GKG: adresy, rozpakowanie, parsowanie
  storage.py      # magazyn S3
  planning.py     # kolejkowanie zakresow czasu
  timeutil.py
scripts/
  backfill.py       # dane historyczne
  enqueue_recent.py # ostatnie godziny (pozniej CronJob w K8s)
  stats.py          # podsumowanie magazynu
tests/
```
