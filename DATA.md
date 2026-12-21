# Źródła danych i licencje

Wszystkie źródła są publiczne i udostępnione do takiego użytku. Czas we wszystkich danych to UTC.

## 1. Godzinowe odsłony Wikipedii (pageviews)

- **Skąd:** https://dumps.wikimedia.org/other/pageviews/ — jeden plik `pageviews-YYYYMMDD-HH0000.gz` na godzinę, od 2015 r.
- **Licencja:** CC0 (domena publiczna).
- **Format:** linie `<projekt> <tytuł> <odsłony> <rozmiar>`, np. `pl.m Mundial_2026 4871 0`.
  `pl` = wersja desktopowa polskiej Wikipedii, `pl.m` = mobilna. Ostatnia kolumna w tych plikach to zawsze 0.
- **Co jest zapisywane:** tylko linie projektów z `PAGEVIEW_PROJECTS` (domyślnie `pl`, `pl.m`), filtrowane w locie podczas pobierania.
  Klucz w magazynie: `pageviews/YYYY/MM/DD/pageviews-YYYYMMDD-HH.txt.gz`.
- **Zasady:** serwer zrzutów pozwala na maksymalnie 3 równoczesne połączenia z jednego adresu IP, dlatego kolejka `dumps` ma łącznie 3 równoległe pobrania.
  User-Agent zawiera nazwę projektu i kontakt (`CONTACT`), zgodnie z polityką Wikimedii.

## 2. Edycje artykułów (MediaWiki API)

- **Skąd:** https://pl.wikipedia.org/w/api.php, `list=allrevisions`, przestrzeń nazw 0 (artykuły), jedna godzina na zadanie.
- **Licencja:** pobierane są wyłącznie metadane edycji (bez treści artykułów). Treść Wikipedii jest na licencji CC BY-SA 4.0.
- **Co jest zapisywane:** JSON Lines, jedna edycja na linię: `pageid`, `title`, `revid`, `parentid`, `timestamp`, `user`, `userid`, `anon`, `temp` (konto tymczasowe), `minor`, `size`, `tags` (np. `mw-reverted`).
  Klucz: `edits/plwiki/YYYY/MM/DD/edits-YYYYMMDD-HH.jsonl.gz`.
- **Zasady:** zapytania po kolei, parametr `maxlag=5` (przy przeciążeniu serwerów zadanie czeka i ponawia), User-Agent z kontaktem.

## 3. GDELT Global Knowledge Graph (GKG 2.1)

- **Skąd:** https://data.gdeltproject.org/gdeltv2/ — plik co 15 minut, dwa strumienie:
  - `english` — media anglojęzyczne (`YYYYMMDDHHMMSS.gkg.csv.zip`),
  - `translation` — media w innych językach tłumaczone maszynowo (`YYYYMMDDHHMMSS.translation.gkg.csv.zip`).
- **Licencja:** dane GDELT są dostępne bez opłat do dowolnego użytku (naukowego, komercyjnego, publicznego) pod warunkiem cytowania projektu GDELT i linku do https://www.gdeltproject.org/.
- **Co jest zapisywane:** z 27 kolumn zostają: `id`, `date`, `source`, `url`, `lang`, `tone` (wydźwięk), `persons`, `organizations`, `themes`.
  Ze strumienia `translation` tylko artykuły w językach z `GDELT_LANGS` (domyślnie polski).
  Klucz: `gdelt/<strumień>/YYYY/MM/DD/gkg-YYYYMMDDHHMMSS.jsonl.gz`.
- **Uwaga:** nazwy osób i organizacji są znormalizowane do angielskiego i małych liter (np. `robert lewandowski`), więc dopasowanie do tytułów Wikipedii jest osobnym krokiem.

## Skala

Pomiar dla jednej godziny / jednego slotu (2026-12-02 12:00 UTC):

| Źródło | Pobrane | Zapisane | Wiersze |
|---|---|---|---|
| pageviews (1 h) | 51,7 MB | 1,05 MB | 5 858 564 → 120 868 |
| edycje plwiki (1 h) | 0,08 MB | 0,01 MB | 376 edycji, 2 zapytania |
| GDELT english (15 min) | 5,3 MB | 0,29 MB | 1231 artykułów |
| GDELT translation (15 min) | 15,3 MB | 0,02 MB | 3984 → 95 (polskie) |

Szacunek dla 3 miesięcy (~2200 godzin, ~8800 slotów GDELT): **ok. 300 GB pobranych, ok. 5 GB zapisanych**.
Aktualne liczby dla tego, co faktycznie jest w magazynie, pokazuje `python -m scripts.stats`.
