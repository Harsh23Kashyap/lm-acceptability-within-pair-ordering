"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import project_data  # noqa: E402

PKG = project_data.PKG
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    with open(DIST) as f:
        data = json.load(f)
    with open(os.path.join(PKG, "claims.json")) as f:
        claims = {c["id"]: c for c in json.load(f)["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
            continue
        for key in ("text", "label", "evidence", "display_values"):
            if src[key] != c[key]:
                problems.append(f"claim {c['id']} {key} differs from claims.json")
    if len(data["claims"]) != len(claims):
        problems.append(f"{len(data['claims'])} claims projected, {len(claims)} in claims.json")
    _, cases, checks, margin = project_data.projection()
    for name, fresh in (("cases", cases), ("checks", checks), ("margin", margin)):
        if data.get(name) != json.loads(json.dumps(fresh)):
            problems.append(f"{name} differ from a fresh projection of results/")
    for case in data["cases"]:
        for m in case["measures"]:
            if m["claim"] not in case["claims"]:
                problems.append(f"{case['id']}: measure '{m['label']}' cites {m['claim']}, not listed for the case")
        for side in case["beside"]:
            if side["claim"] not in claims:
                problems.append(f"{case['id']}: beside claim {side['claim']} not in claims.json")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the data")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
