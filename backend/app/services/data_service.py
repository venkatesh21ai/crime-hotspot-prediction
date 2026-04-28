from __future__ import annotations

from typing import Any


Record = dict[str, Any]

DISTRICTS: list[dict[str, Any]] = [
    {"district": "Ariyalur", "latitude": 11.1390, "longitude": 79.0786, "aliases": ["Ariyalur", "Jayankondam", "Udayarpalayam", "Sendurai"]},
    {"district": "Chengalpattu", "latitude": 12.6819, "longitude": 79.9836, "aliases": ["Chengalpattu", "Tambaram", "Pallavaram", "Guduvancheri", "Maraimalai Nagar"]},
    {"district": "Chennai", "latitude": 13.0827, "longitude": 80.2707, "aliases": ["Chennai", "Perambur", "Ayanavaram", "Egmore", "Anna Salai", "T Nagar", "Adyar", "Thiruvanmiyur"]},
    {"district": "Coimbatore", "latitude": 11.0168, "longitude": 76.9558, "aliases": ["Coimbatore", "Pollachi", "Mettupalayam", "Sulur", "Irugur", "Marudhamalai"]},
    {"district": "Cuddalore", "latitude": 11.7447, "longitude": 79.7680, "aliases": ["Cuddalore", "Chidambaram", "Panruti", "Parangipettai", "Vriddhachalam"]},
    {"district": "Dharmapuri", "latitude": 12.1211, "longitude": 78.1582, "aliases": ["Dharmapuri", "Harur", "Pennagaram", "Palacode"]},
    {"district": "Dindigul", "latitude": 10.3624, "longitude": 77.9695, "aliases": ["Dindigul", "Palani", "Oddanchatram", "Nilakottai", "Natham"]},
    {"district": "Erode", "latitude": 11.3410, "longitude": 77.7172, "aliases": ["Erode", "Gobichettipalayam", "Sathyamangalam", "Perundurai", "Bhavani"]},
    {"district": "Kallakurichi", "latitude": 11.7401, "longitude": 78.9590, "aliases": ["Kallakurichi", "Ulundurpet", "Sankarapuram", "Chinnasalem"]},
    {"district": "Kancheepuram", "latitude": 12.8342, "longitude": 79.7036, "aliases": ["Kancheepuram", "Sriperumbudur", "Kundrathur", "Walajabad"]},
    {"district": "Karur", "latitude": 10.9601, "longitude": 78.0766, "aliases": ["Karur", "Kulithalai", "Krishnarayapuram", "Aravakurichi"]},
    {"district": "Krishnagiri", "latitude": 12.5186, "longitude": 78.2137, "aliases": ["Krishnagiri", "Hosur", "Denkanikottai", "Uthangarai"]},
    {"district": "Madurai", "latitude": 9.9252, "longitude": 78.1198, "aliases": ["Madurai", "Samayanallur", "Thirumangalam", "Kamarajar Salai", "Melur"]},
    {"district": "Mayiladuthurai", "latitude": 11.1035, "longitude": 79.6550, "aliases": ["Mayiladuthurai", "Kuthalam", "Sirkazhi", "Kollidam"]},
    {"district": "Nagapattinam", "latitude": 10.7661, "longitude": 79.8421, "aliases": ["Nagapattinam", "Velankanni", "Kilvelur", "Vedaranyam"]},
    {"district": "Kanniyakumari", "latitude": 8.0883, "longitude": 77.5385, "aliases": ["Kanniyakumari", "Nagercoil", "Marthandam", "Colachel", "Kuzhithurai"]},
    {"district": "Namakkal", "latitude": 11.2189, "longitude": 78.1674, "aliases": ["Namakkal", "Rasipuram", "Tiruchengode", "Paramathi Velur"]},
    {"district": "Nilgiris", "latitude": 11.4064, "longitude": 76.6932, "aliases": ["Nilgiris", "Udhagamandalam", "Ooty", "Coonoor", "Kotagiri", "Gudalur"]},
    {"district": "Perambalur", "latitude": 11.2342, "longitude": 78.8800, "aliases": ["Perambalur", "Kunnam", "Veppanthattai", "Alathur"]},
    {"district": "Pudukkottai", "latitude": 10.3797, "longitude": 78.8208, "aliases": ["Pudukkottai", "Aranthangi", "Embal", "Alangudi"]},
    {"district": "Ramanathapuram", "latitude": 9.3639, "longitude": 78.8395, "aliases": ["Ramanathapuram", "Paramakudi", "Rameswaram", "Mudukulathur"]},
    {"district": "Ranipet", "latitude": 12.9273, "longitude": 79.3331, "aliases": ["Ranipet", "Arcot", "Walajah", "Sholinghur"]},
    {"district": "Salem", "latitude": 11.6643, "longitude": 78.1460, "aliases": ["Salem", "Attur", "Mettur", "Omalur", "Edappadi"]},
    {"district": "Sivaganga", "latitude": 9.8476, "longitude": 78.4836, "aliases": ["Sivaganga", "Karaikudi", "Manamadurai", "Devakottai"]},
    {"district": "Tenkasi", "latitude": 8.9595, "longitude": 77.3152, "aliases": ["Tenkasi", "Courtallam", "Sankarankovil", "Kadayanallur"]},
    {"district": "Thanjavur", "latitude": 10.7870, "longitude": 79.1378, "aliases": ["Thanjavur", "Kumbakonam", "Orathanadu", "Pattukkottai", "Thiruvidaimarudur"]},
    {"district": "Theni", "latitude": 10.0104, "longitude": 77.4778, "aliases": ["Theni", "Periyakulam", "Bodinayakanur", "Cumbum", "Uthamapalayam"]},
    {"district": "Thoothukudi", "latitude": 8.7642, "longitude": 78.1348, "aliases": ["Thoothukudi", "Tuticorin", "Sathankulam", "Kovilpatti", "Tiruchendur", "Ettayapuram"]},
    {"district": "Tiruchirappalli", "latitude": 10.7905, "longitude": 78.7047, "aliases": ["Tiruchirappalli", "Trichy", "Srirangam", "Thiruverumbur", "Lalgudi"]},
    {"district": "Tirunelveli", "latitude": 8.7139, "longitude": 77.7567, "aliases": ["Tirunelveli", "Nellai", "Cheranmahadevi", "Seevalaperi", "Nanguneri", "Palayamkottai"]},
    {"district": "Tirupathur", "latitude": 12.4957, "longitude": 78.5678, "aliases": ["Tirupathur", "Tirupattur", "Vaniyambadi", "Ambur", "Jolarpettai"]},
    {"district": "Tiruppur", "latitude": 11.1085, "longitude": 77.3411, "aliases": ["Tiruppur", "Dharapuram", "Udumalaipettai", "Avinashi", "Palladam"]},
    {"district": "Tiruvallur", "latitude": 13.1430, "longitude": 79.9089, "aliases": ["Tiruvallur", "Avadi", "Ponneri", "Gummidipoondi", "Tiruttani"]},
    {"district": "Tiruvannamalai", "latitude": 12.2253, "longitude": 79.0747, "aliases": ["Tiruvannamalai", "Kalasapakkam", "Arani", "Cheyyar", "Polur"]},
    {"district": "Tiruvarur", "latitude": 10.7724, "longitude": 79.6368, "aliases": ["Tiruvarur", "Mannargudi", "Needamangalam", "Koothanallur"]},
    {"district": "Vellore", "latitude": 12.9165, "longitude": 79.1325, "aliases": ["Vellore", "Katpadi", "Gudiyatham", "Pernambut"]},
    {"district": "Viluppuram", "latitude": 11.9390, "longitude": 79.4877, "aliases": ["Viluppuram", "Villupuram", "Thiruvennainallur", "Kannarampattu", "Tindivanam"]},
    {"district": "Virudhunagar", "latitude": 9.5851, "longitude": 77.9570, "aliases": ["Virudhunagar", "Sivakasi", "Rajapalayam", "Aruppukottai", "Sattur"]},
]

CRIME_PATTERNS: list[dict[str, str]] = [
    {"crime_type": "Murder", "issue": "Revenge conflict", "desc": "A murder investigation was registered after an attack linked to prior enmity and local rivalry in the area."},
    {"crime_type": "Robbery", "issue": "Cash and valuables theft", "desc": "A robbery complaint involving cash, jewellery, or valuables was recorded from a house, shop, or vehicle in the location."},
    {"crime_type": "Sexual Assault", "issue": "Violation of women’s safety", "desc": "A sexual assault complaint involving a woman or young victim was taken up for inquiry by the police."},
    {"crime_type": "Gang Rape", "issue": "Group sexual offence", "desc": "A gang rape case was registered based on allegations involving multiple accused in the location."},
    {"crime_type": "Fraud", "issue": "Financial cheating", "desc": "A fraud complaint involving money transfer, job promise, travel booking, or investment cheating was recorded."},
    {"crime_type": "Honour Killing", "issue": "Relationship and social hostility", "desc": "An honour killing case linked to relationship conflict and social hostility was investigated in the area."},
    {"crime_type": "Double Murder", "issue": "Group assault", "desc": "A double murder case was recorded after a violent attack on two victims in a single incident."},
    {"crime_type": "POCSO Offence", "issue": "Child protection violation", "desc": "A child protection case under POCSO-related provisions was taken up for inquiry in the district."},
    {"crime_type": "Armed Assault", "issue": "Weapon-based attack", "desc": "An armed assault case involving knives, sickles, or iron weapons was registered in the area."},
    {"crime_type": "Transport Crime", "issue": "Crime during travel", "desc": "A crime connected to train, bus, or road travel was reported and investigated."},
    {"crime_type": "Domestic Violence", "issue": "Household abuse dispute", "desc": "A domestic violence complaint based on abuse, family conflict, or repeated intimidation was recorded."},
    {"crime_type": "Extortion", "issue": "Threat-based money demand", "desc": "An extortion complaint involving threats, coercion, or area-based pressure for money was reported."},
    {"crime_type": "Cyber Fraud", "issue": "Mobile and online cheating", "desc": "A cyber fraud complaint involving UPI, OTP, fake links, or social media deception was registered."},
    {"crime_type": "Witness Murder", "issue": "Obstruction of testimony", "desc": "A witness-related murder or intimidation case was investigated to examine obstruction of justice."},
    {"crime_type": "Crime Against Minor", "issue": "Offence against a minor", "desc": "A complaint involving an offence against a minor was registered based on family or local reports."},
    {"crime_type": "Property Dispute Murder", "issue": "Land and inheritance conflict", "desc": "A murder or serious assault connected to property, land, or inheritance dispute was recorded."},
    {"crime_type": "Custody Complaint", "issue": "Custody-related allegation", "desc": "A complaint related to police custody, remand handling, or interrogation procedure was recorded."},
    {"crime_type": "Festival Violence", "issue": "Temple or festival clash", "desc": "A crime linked to a temple event, local procession, or festival-related clash was investigated."},
    {"crime_type": "Gang Rivalry Murder", "issue": "History-sheeter rivalry", "desc": "A gang rivalry or history-sheeter-linked murder case was registered after a targeted attack."},
    {"crime_type": "Women Safety Complaint", "issue": "Harassment and stalking", "desc": "A complaint involving harassment, stalking, or threats to women’s safety was taken up for inquiry."},
]
TIME_SLOTS = [
    "6:00 AM", "9:00 AM", "1:00 PM", "5:00 PM", "8:00 PM",
    "10:00 PM", "12:00 AM", "Early Morning", "Travel Time", "Unknown",
]


def load_records() -> list[Record]:
    records: list[Record] = []
    years = [2021, 2022, 2023, 2024, 2025, 2026]
    months = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]
    for district_index, district_info in enumerate(DISTRICTS):
        district = district_info["district"]
        aliases = district_info["aliases"]
        for idx in range(20):
            pattern = CRIME_PATTERNS[idx % len(CRIME_PATTERNS)]
            year = years[idx % len(years)]
            if year == 2026:
                month = ((district_index + idx) % 4) + 1
                day = ((district_index * 2 + idx) % 10) + 1
            else:
                month = months[(district_index + idx) % len(months)]
                day = ((district_index * 3 + idx * 2) % 27) + 1
            area = aliases[idx % len(aliases)]
            records.append(
                {
                    "id": f"{normalize_text(district).replace(' ', '-')}-{idx+1}",
                    "district": district,
                    "area_name": area,
                    "crime_type": pattern["crime_type"],
                    "incident_date": f"{year}-{month:02d}-{day:02d}",
                    "incident_time": TIME_SLOTS[idx % len(TIME_SLOTS)],
                    "short_description": f"In {area}, {pattern['desc']}",
                    "case_issue": pattern["issue"],
                    "court_judgment": f"This is a structured district-level Tamil Nadu demo record for {district}, shown in the current investigation / court-tracking format.",
                    "state": "Tamil Nadu",
                    "aliases": aliases,
                    "latitude": district_info["latitude"],
                    "longitude": district_info["longitude"],
                }
            )
    return records


def normalize_text(value: str | None) -> str:
    return " ".join(str(value or "").strip().lower().split())


def _district_lookup() -> dict[str, dict[str, Any]]:
    lookup: dict[str, dict[str, Any]] = {}
    for item in DISTRICTS:
        lookup[normalize_text(item["district"])] = item
        for alias in item["aliases"]:
            lookup[normalize_text(alias)] = item
    return lookup


def district_for_query(q: str) -> dict[str, Any] | None:
    lookup = _district_lookup()
    key = normalize_text(q)
    if not key:
        return None
    if key in lookup:
        return lookup[key]
    contains = [value for alias, value in lookup.items() if key in alias]
    if contains:
        return contains[0]
    fuzzy = get_close_matches(key, list(lookup.keys()), n=1, cutoff=0.55)
    if fuzzy:
        return lookup[fuzzy[0]]
    return None


def filter_records(records: list[Record], q: str = "", limit: int = 20) -> list[Record]:
    district_info = district_for_query(q)
    if district_info is None:
        return []
    district_name = district_info["district"]
    filtered = [record for record in records if record["district"] == district_name]
    filtered.sort(key=lambda item: str(item.get("incident_date", "")), reverse=True)
    return filtered[:limit]


def featured_record(records: list[Record], q: str = "") -> Record | None:
    matches = filter_records(records, q=q, limit=1)
    return matches[0] if matches else None


def area_suggestions(records: list[Record], q: str = "", limit: int = 10) -> list[str]:
    names: set[str] = set()
    for item in DISTRICTS:
        names.add(item["district"])
        for alias in item["aliases"]:
            names.add(alias)
    all_names = sorted(names)
    key = normalize_text(q)
    if not key:
        return all_names[:limit]
    contains = [name for name in all_names if key in normalize_text(name)]
    if contains:
        return contains[:limit]
    fuzzy = get_close_matches(key, [normalize_text(name) for name in all_names], n=limit, cutoff=0.5)
    lookup = {normalize_text(name): name for name in all_names}
    return [lookup[item] for item in fuzzy if item in lookup][:limit]


def resolve_location(records: list[Record], q: str) -> dict[str, Any] | None:
    district_info = district_for_query(q)
    if not district_info:
        return None
    return {
        "label": district_info["district"],
        "district": district_info["district"],
        "latitude": district_info["latitude"],
        "longitude": district_info["longitude"],
    }


def map_points(records: list[Record]) -> list[dict[str, Any]]:
    return [
        {
            "label": item["district"],
            "district": item["district"],
            "latitude": item["latitude"],
            "longitude": item["longitude"],
        }
        for item in DISTRICTS
    ]
