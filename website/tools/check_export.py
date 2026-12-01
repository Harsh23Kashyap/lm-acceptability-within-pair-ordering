"""Check an evidence record downloaded from the site.

Usage: python3 website/tools/check_export.py <record.json> [data.json]

Accepts the record only if its provenance matches the site data (package version and data sha256), every claim id
exists, every value it carries is the value the site data holds for that setting, and each verdict follows from its
interval under the sealed margin (the interval part of the rule in src/decide.py). Exit 0 on accept, 1 on reject.
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DATA = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]


def interval_verdict(lo, hi, margin):
    if -margin <= lo and hi <= margin:
        return "supported"
    if lo > 0:
        return "refuted: MORCELA orders pairs better than SLOR"
    if hi < 0:
        return "refuted: MORCELA orders pairs worse than SLOR"
    return "inconclusive"


def check(record, data):
    problems = []
    if record.get("schema") != 1:
        problems.append("schema is not 1")
    if record.get("package_version") != data["package_version"]:
        problems.append("package_version does not match the site data")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("the site data does not match its own sha256")
    if record.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 does not match the site data")
    claim_ids = {c["id"] for c in data["claims"]}
    unknown = [c for c in record.get("claim_ids", []) if c not in claim_ids]
    if unknown or not record.get("claim_ids"):
        problems.append(f"claim ids missing or unknown: {unknown}")
    cases = {c["id"]: c for c in data["cases"]}
    settings = record.get("settings", [])
    if not settings:
        problems.append("no settings in the record")
    for s in settings:
        case = cases.get(s.get("id"))
        if not case:
            problems.append(f"unknown setting {s.get('id')}")
            continue
        if s.get("title") != case["title"]:
            problems.append(f"{case['id']}: title differs")
        if s.get("measures") != case["measures"]:
            problems.append(f"{case['id']}: measures differ from the site data")
        for cid in case["claims"] + [side["claim"] for side in case["beside"]]:
            if cid not in record.get("claim_ids", []):
                problems.append(f"{case['id']}: claim {cid} not listed in claim_ids")
        if case["interval"]:
            iv = s.get("interval") or {}
            if iv != case["interval"]:
                problems.append(f"{case['id']}: interval differs from the site data")
            expected = interval_verdict(iv.get("lo", 0), iv.get("hi", 0), data["margin"]["value"])
            verdict = (s.get("verdict") or {}).get("text", "")
            if not verdict.startswith(expected):
                problems.append(f"{case['id']}: verdict '{verdict}' does not follow from the interval (expected '{expected}')")
    return problems


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    with open(sys.argv[1]) as f:
        record = json.load(f)
    data_path = sys.argv[2] if len(sys.argv) > 2 else next(p for p in DEFAULT_DATA if os.path.exists(p))
    with open(data_path) as f:
        data = json.load(f)
    problems = check(record, data)
    for p in problems:
        print("REJECT", p)
    if not problems:
        names = ", ".join(s["id"] for s in record["settings"])
        print(f"ACCEPT evidence record for {names}; data sha256 {data['data_sha256'][:12]}; claims {' '.join(record['claim_ids'])}")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
