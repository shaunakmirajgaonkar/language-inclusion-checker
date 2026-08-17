import pandas as pd
from pathlib import Path
REQ = ['notice_id', 'notice_title', 'primary_language', 'notice_text', 'target_reading_level', 'available_languages', 'required_languages', 'emergency_notice', 'translated_version_available', 'action_steps_present', 'contact_information_present', 'publication_channels']
p = Path(__file__).parent / "data" / "public_notice_registry.csv"
df = pd.read_csv(p)
missing = [c for c in REQ if c not in df.columns]
if missing: raise SystemExit("Missing: " + ", ".join(missing))
if df["notice_id"].duplicated().any(): raise SystemExit("Duplicate notice_id values found")
if df.empty: raise SystemExit("Dataset is empty")
print(f"VALID: {len(df)} notice records")
