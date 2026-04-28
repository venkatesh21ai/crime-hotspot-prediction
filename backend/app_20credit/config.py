from __future__ import annotations

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data" / "monthly_real"
ARTIFACTS_DIR = BASE_DIR / "artifacts" / "research"
TEMPLATES_DIR = BASE_DIR / "frontend" / "templates"
STATIC_DIR = BASE_DIR / "frontend" / "static"

MONTHLY_DATA_PATH = DATA_DIR / "tamil_nadu_monthly_crime_lab.csv"
UPLOAD_TEMPLATE_PATH = DATA_DIR / "official_month_upload_template.csv"
OFFICIAL_UPLOAD_PATH = DATA_DIR / "official_monthly_import.csv"
OFFICIAL_UPLOAD_METADATA_PATH = DATA_DIR / "official_monthly_import_metadata.json"
MODEL_BUNDLE_PATH = ARTIFACTS_DIR / "research_model_bundle.joblib"
METRICS_PATH = ARTIFACTS_DIR / "research_model_metrics.json"

DISTRICTS = [
    {"district": "Ariyalur", "lat": 11.14, "lon": 79.08, "aliases": ["ariyalur", "jayamkondam"]},
    {"district": "Chengalpattu", "lat": 12.69, "lon": 79.98, "aliases": ["chengalpattu", "tambaram", "kelambakkam"]},
    {"district": "Chennai", "lat": 13.08, "lon": 80.27, "aliases": ["chennai", "anna salai", "perambur", "avadi", "adyar", "tambaram"]},
    {"district": "Coimbatore", "lat": 11.02, "lon": 76.96, "aliases": ["coimbatore", "kovai", "pollachi", "mettupalayam"]},
    {"district": "Cuddalore", "lat": 11.74, "lon": 79.77, "aliases": ["cuddalore", "chidambaram", "neyveli"]},
    {"district": "Dharmapuri", "lat": 12.13, "lon": 78.16, "aliases": ["dharmapuri", "palacode", "harur"]},
    {"district": "Dindigul", "lat": 10.36, "lon": 77.98, "aliases": ["dindigul", "palani", "oddanchatram"]},
    {"district": "Erode", "lat": 11.34, "lon": 77.72, "aliases": ["erode", "gobichettipalayam", "sathyamangalam"]},
    {"district": "Kallakurichi", "lat": 11.74, "lon": 78.96, "aliases": ["kallakurichi", "ulundurpet"]},
    {"district": "Kancheepuram", "lat": 12.84, "lon": 79.7, "aliases": ["kancheepuram", "sriperumbudur"]},
    {"district": "Kanyakumari", "lat": 8.08, "lon": 77.54, "aliases": ["kanyakumari", "nagercoil", "marthandam"]},
    {"district": "Karur", "lat": 10.96, "lon": 78.08, "aliases": ["karur", "kulithalai"]},
    {"district": "Krishnagiri", "lat": 12.52, "lon": 78.21, "aliases": ["krishnagiri", "hosur"]},
    {"district": "Madurai", "lat": 9.93, "lon": 78.12, "aliases": ["madurai", "samayanallur", "thiruparankundram"]},
    {"district": "Mayiladuthurai", "lat": 11.1, "lon": 79.65, "aliases": ["mayiladuthurai", "kuthalam", "sirkazhi"]},
    {"district": "Nagapattinam", "lat": 10.77, "lon": 79.84, "aliases": ["nagapattinam", "velankanni"]},
    {"district": "Namakkal", "lat": 11.22, "lon": 78.17, "aliases": ["namakkal", "tiruchengode"]},
    {"district": "Nilgiris", "lat": 11.41, "lon": 76.7, "aliases": ["nilgiris", "ooty", "coonoor"]},
    {"district": "Perambalur", "lat": 11.23, "lon": 78.88, "aliases": ["perambalur"]},
    {"district": "Pudukkottai", "lat": 10.38, "lon": 78.82, "aliases": ["pudukkottai", "embal"]},
    {"district": "Ramanathapuram", "lat": 9.37, "lon": 78.83, "aliases": ["ramanathapuram", "paramakudi", "rameswaram"]},
    {"district": "Ranipet", "lat": 12.93, "lon": 79.33, "aliases": ["ranipet", "arcot"]},
    {"district": "Salem", "lat": 11.66, "lon": 78.15, "aliases": ["salem", "attur", "mettur"]},
    {"district": "Sivaganga", "lat": 9.85, "lon": 78.48, "aliases": ["sivaganga", "karaikudi"]},
    {"district": "Tenkasi", "lat": 8.96, "lon": 77.32, "aliases": ["tenkasi", "courtallam"]},
    {"district": "Thanjavur", "lat": 10.79, "lon": 79.14, "aliases": ["thanjavur", "kumbakonam"]},
    {"district": "Theni", "lat": 10.01, "lon": 77.48, "aliases": ["theni", "periyakulam"]},
    {"district": "Thoothukudi", "lat": 8.76, "lon": 78.13, "aliases": ["thoothukudi", "tuticorin", "sathankulam", "kovilpatti"]},
    {"district": "Tiruchirappalli", "lat": 10.79, "lon": 78.7, "aliases": ["tiruchirappalli", "trichy", "srirangam"]},
    {"district": "Tirunelveli", "lat": 8.73, "lon": 77.7, "aliases": ["tirunelveli", "nellai", "seevalaperi"]},
    {"district": "Tirupathur", "lat": 12.5, "lon": 78.57, "aliases": ["tirupathur", "vaniyambadi"]},
    {"district": "Tiruppur", "lat": 11.1, "lon": 77.35, "aliases": ["tiruppur", "dharapuram"]},
    {"district": "Tiruvallur", "lat": 13.14, "lon": 79.91, "aliases": ["tiruvallur", "ponneri"]},
    {"district": "Tiruvannamalai", "lat": 12.23, "lon": 79.07, "aliases": ["tiruvannamalai", "kalasapakkam"]},
    {"district": "Tiruvarur", "lat": 10.77, "lon": 79.64, "aliases": ["tiruvarur", "mannargudi"]},
    {"district": "Vellore", "lat": 12.92, "lon": 79.13, "aliases": ["vellore", "katpadi"]},
    {"district": "Viluppuram", "lat": 11.94, "lon": 79.49, "aliases": ["villupuram", "viluppuram", "tindivanam"]},
    {"district": "Virudhunagar", "lat": 9.59, "lon": 77.96, "aliases": ["virudhunagar", "sivakasi", "rajapalayam"]},
]

CRIME_COLUMNS = [
    "murder_cases",
    "attempt_to_murder_cases",
    "women_safety_cases",
    "sexual_offence_cases",
    "cyber_crime_cases",
    "property_crime_cases",
    "economic_offence_cases",
]
