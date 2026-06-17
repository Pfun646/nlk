"""
Data loading and sample data generation utilities for Kenya Institutions Dashboard.
"""

import pandas as pd
import numpy as np
import os
import random

# ─── Kenya county centres (lat/lon) ────────────────────────────────────────────
COUNTY_CENTRES = {
    "Nairobi": (-1.2921, 36.8219),
    "Mombasa": (-4.0435, 39.6682),
    "Kisumu": (-0.0917, 34.7679),
    "Nakuru": (-0.3031, 36.0800),
    "Eldoret": (0.5143, 35.2698),
    "Kiambu": (-1.0314, 36.8348),
    "Machakos": (-1.5177, 37.2634),
    "Meru": (0.0469, 37.6491),
    "Nyeri": (-0.4166, 36.9517),
    "Kakamega": (0.2827, 34.7519),
    "Kisii": (-0.6817, 34.7667),
    "Thika": (-1.0332, 37.0693),
    "Garissa": (-0.4532, 39.6461),
    "Kitui": (-1.3667, 38.0167),
    "Embu": (-0.5300, 37.4500),
    "Bungoma": (0.5635, 34.5606),
    "Kilifi": (-3.6305, 39.8499),
    "Nandi": (0.1833, 35.1667),
    "Kericho": (-0.3714, 35.2863),
    "Muranga": (-0.7167, 37.1500),
    "Bomet": (-0.7841, 35.3414),
    "Vihiga": (0.0735, 34.7236),
    "Siaya": (-0.0617, 34.2878),
    "Homa Bay": (-0.5274, 34.4570),
    "Migori": (-1.0634, 34.4731),
    "Kwale": (-4.1820, 39.4600),
    "Kajiado": (-1.8516, 36.7820),
    "Nyandarua": (-0.1833, 36.3500),
    "Laikipia": (0.3606, 36.7819),
    "Samburu": (1.0667, 36.9667),
    "Trans Nzoia": (1.0167, 34.9500),
    "Uasin Gishu": (0.5143, 35.2698),
    "Elgeyo Marakwet": (0.5000, 35.5000),
    "West Pokot": (1.7167, 35.1167),
    "Turkana": (3.1167, 35.5962),
    "Marsabit": (2.3284, 37.9897),
    "Isiolo": (0.3543, 37.5820),
    "Tana River": (-1.5000, 40.0333),
    "Lamu": (-2.2686, 40.9020),
    "Taita Taveta": (-3.3167, 38.3500),
    "Mandera": (3.9333, 41.8667),
    "Wajir": (1.7500, 40.0667),
    "Pokot": (1.2500, 35.2000),
    "Baringo": (0.4667, 36.0833),
    "Kirinyaga": (-0.5592, 37.2832),
    "Murang'a": (-0.7167, 37.1500),
    "Tharaka Nithi": (0.2996, 38.0694),
}

INSTITUTION_TYPES = ["University", "TVET", "College"]

UNIVERSITY_NAMES = [
    "University of Nairobi", "Kenyatta University", "Moi University",
    "Jomo Kenyatta University", "Egerton University", "Maseno University",
    "Technical University of Kenya", "Strathmore University",
    "United States International University", "Mount Kenya University",
    "Daystar University", "Africa Nazarene University",
    "Catholic University of Eastern Africa", "Kenya Methodist University",
    "Masinde Muliro University", "Chuka University", "Embu University",
    "Machakos University", "Laikipia University", "Kisii University",
    "Rongo University", "Kibabii University", "Murang'a University",
    "University of Kabianga", "Pwani University", "Jaramogi Oginga Odinga University",
]

TVET_NAMES = [
    "National Polytechnic", "Institute of Technology",
    "Technical Training Institute", "Vocational Training Centre",
    "Skills Development Centre", "Technical and Vocational College",
    "Youth Polytechnic", "Industrial Training Institute",
    "Kenya Coast National Polytechnic", "Eldoret National Polytechnic",
    "Kisumu Polytechnic", "Mombasa Technical Training Institute",
    "Kabete National Polytechnic", "Sigalagala National Polytechnic",
    "Ramogi Institute of Advanced Technology", "Bumbe Technical Training Institute",
]

COLLEGE_NAMES = [
    "Teachers College", "Nursing College", "Agricultural College",
    "Medical Training Centre", "Business College", "Law College",
    "Kenya Science and Technology College", "Community College",
    "Kenya Technical College", "Institute of Administration",
    "Kenya School of Law", "Kenya Medical Training College",
    "Kenya Institute of Mass Communication", "Kenya School of Revenue Administration",
    "College of Insurance", "Kenya School of Monetary Studies",
    "Cooperative College of Kenya", "Hotel and Tourism Management Institute",
]

FIRST_NAMES = ["James", "Mary", "John", "Grace", "Peter", "Faith", "David", "Joyce",
               "Joseph", "Esther", "Daniel", "Ruth", "Samuel", "Hannah", "Michael",
               "Elizabeth", "Robert", "Catherine", "George", "Alice", "Charles",
               "Margaret", "Thomas", "Jane", "Henry", "Susan", "Francis", "Agnes"]

LAST_NAMES = ["Kamau", "Ochieng", "Wanjiku", "Mwangi", "Otieno", "Njoroge", "Auma",
              "Kariuki", "Owino", "Nyambura", "Kimani", "Were", "Wambua", "Korir",
              "Chebet", "Mutua", "Omondi", "Wainaina", "Gitau", "Langat",
              "Cheptoo", "Mutuku", "Achieng", "Njuguna", "Kibet", "Makau"]


def _make_phone():
    prefix = random.choice(["0700", "0711", "0720", "0722", "0733", "0740", "0755"])
    return f"{prefix}{random.randint(100000, 999999)}"


def _make_email(institution_name: str, county: str) -> str:
    slug = institution_name.lower().replace(" ", "").replace("'", "")[:12]
    domain = random.choice(["ac.ke", "edu.ke", "org.ke"])
    return f"info@{slug}.{domain}"


def _make_website(institution_name: str) -> str:
    slug = institution_name.lower().replace(" ", "").replace("'", "")[:15]
    return f"https://www.{slug}.ac.ke"


def generate_sample_data(n: int = 100) -> pd.DataFrame:
    """Generate n realistic sample Kenyan institutions."""
    random.seed(42)
    np.random.seed(42)

    counties = list(COUNTY_CENTRES.keys())
    rows = []

    for i in range(n):
        itype = random.choices(INSTITUTION_TYPES, weights=[20, 45, 35])[0]
        county = random.choice(counties)
        lat0, lon0 = COUNTY_CENTRES[county]
        lat = lat0 + np.random.uniform(-0.15, 0.15)
        lon = lon0 + np.random.uniform(-0.15, 0.15)

        if itype == "University":
            base = random.choice(UNIVERSITY_NAMES)
            name = f"{base} – {county} Campus" if random.random() > 0.6 else base
        elif itype == "TVET":
            base = random.choice(TVET_NAMES)
            name = f"{county} {base}"
        else:
            base = random.choice(COLLEGE_NAMES)
            name = f"{county} {base}"

        contact = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
        phone = _make_phone() if random.random() > 0.05 else ""
        email = _make_email(name, county) if random.random() > 0.08 else ""
        website = _make_website(name) if random.random() > 0.10 else ""

        sub_county = f"{county} Central" if random.random() > 0.5 else f"{county} East"

        rows.append({
            "institution_name": name,
            "institution_type": itype,
            "county": county,
            "sub_county": sub_county,
            "contact_person": contact,
            "phone": phone,
            "email": email,
            "website": website,
            "latitude": round(lat, 6),
            "longitude": round(lon, 6),
        })

    return pd.DataFrame(rows)


def load_data(filepath: str = "data/institutions.csv") -> pd.DataFrame:
    """Load institutions data. Falls back to generated sample if file absent."""
    if os.path.exists(filepath):
        df = pd.read_csv(filepath)
    else:
        df = generate_sample_data(100)
        os.makedirs(os.path.dirname(filepath) if os.path.dirname(filepath) else ".", exist_ok=True)
        df.to_csv(filepath, index=False)

    # Normalise types
    df["institution_type"] = df["institution_type"].astype(str).str.strip()
    df["county"] = df["county"].astype(str).str.strip()
    df["latitude"] = pd.to_numeric(df["latitude"], errors="coerce")
    df["longitude"] = pd.to_numeric(df["longitude"], errors="coerce")
    df["phone"] = df["phone"].astype(str).replace("nan", "")
    df["email"] = df["email"].astype(str).replace("nan", "")
    df["website"] = df["website"].astype(str).replace("nan", "")

    return df


def get_kpi_stats(df: pd.DataFrame) -> dict:
    return {
        "total": len(df),
        "counties": df["county"].nunique(),
        "universities": len(df[df["institution_type"].str.lower() == "university"]),
        "tvets": len(df[df["institution_type"].str.lower() == "tvet"]),
        "colleges": len(df[df["institution_type"].str.lower() == "college"]),
    }


def get_data_quality(df: pd.DataFrame) -> dict:
    total = len(df)
    missing_email = df["email"].isin(["", "nan", None]).sum()
    missing_phone = df["phone"].isin(["", "nan", None]).sum()
    missing_coords = df[["latitude", "longitude"]].isna().any(axis=1).sum()
    duplicates = df.duplicated(subset=["institution_name"], keep=False).sum()

    def pct(n):
        return round(n / total * 100, 1) if total else 0

    return {
        "missing_email": {"count": int(missing_email), "pct": pct(missing_email)},
        "missing_phone": {"count": int(missing_phone), "pct": pct(missing_phone)},
        "missing_coords": {"count": int(missing_coords), "pct": pct(missing_coords)},
        "duplicates": {"count": int(duplicates), "pct": pct(duplicates)},
        "total": total,
    }
