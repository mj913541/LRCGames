"""Read-only Firestore schema inventory for readathonV2_schools.

Run: py map_readathon_firestore_v2.py
Requires: py -m pip install firebase-admin

Only collection paths, document counts, field names, and types are written.
No document IDs, values, or credentials are exported.
"""
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
import json
import sys

import firebase_admin
from firebase_admin import credentials, firestore

KEY = Path(r"C:\Users\malbr\OneDrive\Desktop\keys\lrcquest-3039e-serviceAccount.json")
ROOT_COLLECTION = "readathonV2_schools"
EXPECTED_PROJECT = "lrcquest-3039e"
OUTPUT_DIR = Path(__file__).resolve().parent


def field_type(value):
    if value is None: return "null"
    if isinstance(value, bool): return "boolean"
    if isinstance(value, int): return "integer"
    if isinstance(value, float): return "number"
    if isinstance(value, str): return "string"
    if isinstance(value, bytes): return "bytes"
    if isinstance(value, datetime): return "timestamp"
    if isinstance(value, dict): return "map"
    if isinstance(value, (list, tuple)): return "array"
    return type(value).__name__


def collect_fields(value, prefix, field_types):
    if not isinstance(value, dict):
        return
    for name, item in value.items():
        # Field names are included as requested; values never are.
        field_path = f"{prefix}.{name}" if prefix else str(name)
        field_types[field_path][field_type(item)] += 1
        if isinstance(item, dict):
            collect_fields(item, field_path, field_types)


def main():
    if not KEY.is_file():
        sys.exit(f"Service account key not found at: {KEY}\nCheck the path in the script.")
    # Verify the key's project before connecting; do not print key contents.
    with KEY.open("r", encoding="utf-8") as handle:
        key_meta = json.load(handle)
    if key_meta.get("project_id") != EXPECTED_PROJECT:
        sys.exit("STOP: The service account belongs to a different project. No scan performed.")

    app = firebase_admin.initialize_app(credentials.Certificate(str(KEY)), {"projectId": EXPECTED_PROJECT})
    db = firestore.client(app=app)
    inventory = {}
    scanned = 0

    def scan_collection(collection_ref, display_path):
        nonlocal scanned
        if display_path not in inventory:
            inventory[display_path] = {"document_count": 0, "fields": defaultdict(Counter)}
        entry = inventory[display_path]
        print(f"Scanning: {display_path}", flush=True)
        # list_documents() includes references to missing parent documents that
        # still contain subcollections. stream() alone can miss those entirely.
        for doc_ref in collection_ref.list_documents():
            snapshot = doc_ref.get()
            if snapshot.exists:
                entry["document_count"] += 1
                scanned += 1
                if scanned % 100 == 0:
                    print(f"  Read {scanned} documents so far...", flush=True)
                collect_fields(snapshot.to_dict() or {}, "", entry["fields"])
            # Even a deleted/missing parent document can contain subcollections.
            for subcollection in doc_ref.collections():
                child_path = f"{display_path}/[document]/{subcollection.id}"
                scan_collection(subcollection, child_path)

    try:
        scan_collection(db.collection(ROOT_COLLECTION), ROOT_COLLECTION)
    except Exception as exc:
        print(f"Scan stopped: {type(exc).__name__}: {exc}")
        print("No database changes were made. Please share the error text only, not credentials.")
        sys.exit(1)
    finally:
        firebase_admin.delete_app(app)

    cleaned = {}
    for path, entry in sorted(inventory.items()):
        cleaned[path] = {
            "document_count": entry["document_count"],
            "fields": {name: dict(sorted(types.items())) for name, types in sorted(entry["fields"].items())},
        }
    report = {
        "project": EXPECTED_PROJECT,
        "root_collection": ROOT_COLLECTION,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "total_documents_scanned": scanned,
        "collections": cleaned,
        "privacy_note": "Contains collection names, field names, types and counts only; no document IDs or values.",
    }
    json_path = OUTPUT_DIR / "readathon_structure_map.json"
    txt_path = OUTPUT_DIR / "readathon_structure_map.txt"
    json_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    lines = [f"Firestore structure map — {EXPECTED_PROJECT}", f"Root: {ROOT_COLLECTION}", f"Documents scanned: {scanned}", ""]
    for path, entry in cleaned.items():
        lines.extend([f"COLLECTION: {path}", f"  Documents: {entry['document_count']}"])
        for name, types in entry["fields"].items():
            lines.append(f"  - {name}: {', '.join(types)}")
        lines.append("")
    txt_path.write_text("\n".join(lines), encoding="utf-8")
    print("\nFinished! Files saved next to this script:")
    print(f"  {txt_path.name}\n  {json_path.name}")
    print("IMPORTANT: Review field names for sensitive information before sharing the reports.")


if __name__ == "__main__":
    main()
