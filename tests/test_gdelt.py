import io
import zipfile
from datetime import datetime, timezone

from ingest import gdelt

SLOT = datetime(2026, 12, 2, 12, 15, tzinfo=timezone.utc)


def gkg_line(source, persons, orgs, tone, translation):
    f = [""] * gdelt.N_COLS
    f[gdelt.COL_ID] = "20261202121500-1"
    f[gdelt.COL_DATE] = "20261202121500"
    f[gdelt.COL_SOURCE] = source
    f[gdelt.COL_URL] = f"https://{source}/a"
    f[gdelt.COL_THEMES] = "ELECTION;TAX_FNCACT_PRESIDENT;"
    f[gdelt.COL_PERSONS] = persons
    f[gdelt.COL_ORGS] = orgs
    f[gdelt.COL_TONE] = tone
    f[gdelt.COL_TRANSLATION] = translation
    return "\t".join(f)


def test_urls_and_keys():
    assert gdelt.gkg_url(SLOT, "english").endswith("/20261202121500.gkg.csv.zip")
    assert gdelt.gkg_url(SLOT, "translation").endswith("/20261202121500.translation.gkg.csv.zip")
    assert gdelt.gkg_key(SLOT, "translation") == "gdelt/translation/2026/12/02/gkg-20261202121500.jsonl.gz"


def test_parse_gkg_filters_language():
    text = "\n".join([
        gkg_line("onet.pl", "robert lewandowski;", "fc barcelona", "-1.5,3,4,7", "srclc:pol;eng:GT-POL 1.0"),
        gkg_line("spiegel.de", "olaf scholz", "", "0.5,1,1,2", "srclc:deu;eng:GT-DEU 1.0"),
        "broken\tline",
    ])
    rows, total = gdelt.parse_gkg(text, {"pol"})
    assert total == 3
    assert len(rows) == 1
    r = rows[0]
    assert r["lang"] == "pol" and r["source"] == "onet.pl"
    assert r["persons"] == ["robert lewandowski"]
    assert r["organizations"] == ["fc barcelona"]
    assert r["tone"] == -1.5
    assert r["themes"] == ["ELECTION", "TAX_FNCACT_PRESIDENT"]


def test_parse_gkg_english_feed_without_filter():
    text = gkg_line("bbc.co.uk", "", "", "", "")
    rows, _ = gdelt.parse_gkg(text, None)
    assert rows[0]["lang"] == "eng" and rows[0]["tone"] is None


def test_unzip_single():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("x.gkg.csv", "zażółć")
    assert gdelt.unzip_single(buf.getvalue()) == "zażółć"
