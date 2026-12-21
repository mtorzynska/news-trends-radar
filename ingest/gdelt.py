import io
import zipfile

BASE_URL = "https://data.gdeltproject.org/gdeltv2/"
FEED_SUFFIX = {"english": "gkg.csv.zip", "translation": "translation.gkg.csv.zip"}

# kolumny GKG 2.1 (plik TSV, 27 kolumn)
COL_ID, COL_DATE, COL_SOURCE, COL_URL = 0, 1, 3, 4
COL_THEMES, COL_PERSONS, COL_ORGS, COL_TONE, COL_TRANSLATION = 7, 11, 13, 15, 25
N_COLS = 27


def gkg_url(slot, feed):
    return f"{BASE_URL}{slot:%Y%m%d%H%M%S}.{FEED_SUFFIX[feed]}"


def gkg_key(slot, feed):
    return f"gdelt/{feed}/{slot:%Y/%m/%d}/gkg-{slot:%Y%m%d%H%M%S}.jsonl.gz"


def unzip_single(data):
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        return z.read(z.namelist()[0]).decode("utf-8", errors="replace")


def _split(value):
    return [x for x in value.split(";") if x]


def _tone(value):
    try:
        return float(value.split(",")[0])
    except ValueError:
        return None


def source_lang(translation_info):
    # "srclc:pol;eng:GT-POL 1.0" -> "pol"; pusty = feed angielski
    if not translation_info:
        return "eng"
    return translation_info.split(";")[0].removeprefix("srclc:")


def parse_gkg(text, langs=None):
    # zostaja tylko kolumny potrzebne do dopasowania z Wikipedia
    rows, total = [], 0
    for line in text.splitlines():
        if not line:
            continue
        total += 1
        f = line.split("\t")
        if len(f) < N_COLS:
            continue
        lang = source_lang(f[COL_TRANSLATION])
        if langs and lang not in langs:
            continue
        rows.append({
            "id": f[COL_ID],
            "date": f[COL_DATE],
            "source": f[COL_SOURCE],
            "url": f[COL_URL],
            "lang": lang,
            "tone": _tone(f[COL_TONE]),
            "persons": _split(f[COL_PERSONS]),
            "organizations": _split(f[COL_ORGS]),
            "themes": _split(f[COL_THEMES]),
        })
    return rows, total
