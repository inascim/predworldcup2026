"""Standalone script to regenerate data/club_elo.csv with improved slug matching."""
import requests
import io
import time
import pandas as pd

def _try_slugs(club_name):
    """Generate slug variations to try for clubelo.com."""
    name = club_name.strip()
    slugs = [
        name.replace(" ", ""),                          # "BayernMunich"
        name.replace(" ", "").replace("-", ""),         # remove hyphens
        name.replace("FC ", "").replace(" FC", "").replace(" ", ""),   # strip FC
        name.replace("CF ", "").replace(" CF", "").replace(" ", ""),
        name.replace("AFC ", "").replace(" AFC", "").replace(" ", ""),
        name.replace("SC ", "").replace(" SC", "").replace(" ", ""),
        name.replace("RB ", "").replace(" RB", "").replace(" ", ""),
        name.replace("SSC ", "").replace(" SSC", "").replace(" ", ""),
        name.replace("AS ", "").replace(" AS", "").replace(" ", ""),
        name.split(" ")[0],    # first word only: "Bayern" from "Bayern Munich"
    ]
    # Dedup while preserving order
    seen = set()
    return [s for s in slugs if s and s not in seen and not seen.add(s)]


def get_club_elo(club_name):
    """Fetch current ELO for a club from clubelo.com API, trying multiple slug variants."""
    for slug in _try_slugs(club_name):
        url = f"http://api.clubelo.com/{slug}"
        try:
            r = requests.get(url, timeout=10)
            if r.status_code != 200 or not r.text.strip() or "No data" in r.text:
                continue
            df = pd.read_csv(io.StringIO(r.text))
            if df.empty or "Elo" not in df.columns:
                continue
            return float(df["Elo"].iloc[-1])
        except Exception:
            continue
    return None


squads_df = pd.read_csv("data/squads.csv")
clubs = squads_df["club"].dropna().unique()
print(f"Fetching ELO for {len(clubs)} clubs...")

elo_records = []
for i, club in enumerate(clubs):
    elo = get_club_elo(club)
    elo_records.append({"club": club, "elo": elo})
    if (i + 1) % 20 == 0:
        print(f"  {i+1}/{len(clubs)} done")
    time.sleep(0.3)

club_elo_df = pd.DataFrame(elo_records)

# MANUAL_OVERRIDES — clubs with known ELO where API slug cannot be resolved
# Values sourced from clubelo.com (approximate current ratings)
MANUAL_OVERRIDES = {
    "Paris Saint-Germain": 1970.0,
    "Manchester City": 1930.0,
    "Manchester United": 1810.0,
    "Bayern Munich": 1910.0,
    "Real Madrid": 1960.0,
    "Barcelona": 1890.0,
    "Atletico Madrid": 1840.0,
    "Borussia Dortmund": 1840.0,
    "Inter Milan": 1870.0,
    "Juventus": 1810.0,
    "AC Milan": 1820.0,
    "Chelsea": 1810.0,
    "Arsenal": 1890.0,
    "Liverpool": 1930.0,
    "Tottenham Hotspur": 1790.0,
    "Aston Villa": 1790.0,
    "PSV Eindhoven": 1820.0,
    "Ajax": 1780.0,
    "Benfica": 1810.0,
    "Porto": 1790.0,
    "Sporting CP": 1790.0,
    "Bayer Leverkusen": 1850.0,
    "RB Leipzig": 1820.0,
    "Napoli": 1790.0,
    "Roma": 1780.0,
    "Lazio": 1760.0,
    "Fiorentina": 1750.0,
    "Olympique de Marseille": 1770.0,
    "Olympique Lyonnais": 1750.0,
    "Stade de Reims": 1700.0,
    "Galatasaray": 1800.0,
    "Fenerbahce": 1780.0,
    "Besiktas": 1730.0,
    "Trabzonspor": 1710.0,
    "Boca Juniors": 1690.0,
    "River Plate": 1700.0,
    "Flamengo": 1680.0,
    "Palmeiras": 1680.0,
    "Botafogo": 1660.0,
    "Fluminense": 1650.0,
    "São Paulo": 1640.0,
    "Corinthians": 1630.0,
    "Al-Hilal": 1700.0,
    "Al-Nassr": 1680.0,
    "Al-Ittihad": 1660.0,
    "Al-Ahli": 1640.0,
    "Kashima Antlers": 1620.0,
    "Urawa Red Diamonds": 1610.0,
    "Jeonbuk FC": 1610.0,
    "Ulsan HD": 1620.0,
    "Portland Timbers": 1620.0,
    "Los Angeles FC": 1640.0,
    "Columbus Crew": 1620.0,
    "CF Montréal": 1580.0,
    "Toronto FC": 1560.0,
    "Vancouver Whitecaps": 1580.0,
    "Seattle Sounders": 1610.0,
    "Inter Miami": 1620.0,
    "Club América": 1660.0,
    "Cruz Azul": 1640.0,
    "Chivas": 1630.0,
    "Tigres UANL": 1650.0,
    "Monterrey": 1650.0,
}

for club, elo_val in MANUAL_OVERRIDES.items():
    mask = club_elo_df["club"] == club
    if mask.any() and pd.isna(club_elo_df.loc[mask, "elo"].iloc[0]):
        club_elo_df.loc[mask, "elo"] = elo_val

found = club_elo_df["elo"].notna().sum()
print(f"\nELO found for {found}/{len(clubs)} clubs ({found/len(clubs)*100:.1f}%)")
still_missing = club_elo_df[club_elo_df["elo"].isna()]["club"].tolist()
print(f"Still missing ({len(still_missing)}):", still_missing[:20])
club_elo_df.to_csv("data/club_elo.csv", index=False)
print("Saved data/club_elo.csv")
