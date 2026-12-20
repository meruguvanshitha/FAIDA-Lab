import csv
import json
from pathlib import Path
import urllib.error
import urllib.request

CSV_PATH = Path("students.csv")
FALLBACK_JSON_PATH = Path("extra_students.json")
OUT_JSON_PATH = Path("combined_students.json")
API_URL = "https://jsonplaceholder.typicode.com/users"


def compute_grade(avg: float) -> str:
    if avg >= 90:
        return "A+"
    if avg >= 80:
        return "A"
    if avg >= 70:
        return "B"
    if avg >= 60:
        return "C"
    return "D"


def load_csv_records(path: Path) -> list[dict]:
    records = []
    with path.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            marks = [float(row["m1"]), float(row["m2"]), float(row["m3"])]
            total = sum(marks)
            avg = round(total / len(marks), 2)
            records.append({
                "id": row["id"].strip(),
                "name": row["name"].strip(),
                "marks": marks,
                "total": total,
                "average": avg,
                "grade": compute_grade(avg),
            })
    return records


def fetch_supplementary_data(url: str, fallback_path: Path) -> dict[str, dict]:
    try:
        with urllib.request.urlopen(url, timeout=8) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        return {str(item["id"]): {"email": item.get("email"), "city": item.get("address", {}).get("city")} for item in payload}
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
        if fallback_path.exists():
            data = json.loads(fallback_path.read_text(encoding="utf-8"))
            return {str(k): v for k, v in data.items()}
        return {}


def main() -> None:
    if not CSV_PATH.exists():
        sample = (
            "id,name,m1,m2,m3\n"
            "1,Asha,88,92,85\n"
            "2,Rohan,74,69,81\n"
            "3,Meera,95,91,94\n"
        )
        CSV_PATH.write_text(sample, encoding="utf-8")

    students = load_csv_records(CSV_PATH)
    extras = fetch_supplementary_data(API_URL, FALLBACK_JSON_PATH)

    combined = []
    for s in students:
        entry = dict(s)
        entry["api_info"] = extras.get(s["id"], {"status": "not_found"})
        combined.append(entry)

    OUT_JSON_PATH.write_text(json.dumps(combined, indent=2), encoding="utf-8")
    print(f"Saved {len(combined)} records to {OUT_JSON_PATH}")


if __name__ == "__main__":
    main()
