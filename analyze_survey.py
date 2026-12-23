"""Map anonymous A/B/C survey responses to methods and summarize votes."""

from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path


ROOT = Path("outputs/survey_google_form")
RESPONSES = ROOT / "Penilaian Realisme Hasil Inpainting.csv"
KEY = ROOT / "survey_key_private.csv"
OUT_CSV = ROOT / "survey_results_by_case.csv"
OUT_MD = ROOT / "SURVEY_RESULTS.md"
METHODS = ("telea", "navier_stokes", "lama")


def main() -> None:
    with KEY.open(newline="", encoding="utf-8-sig") as f:
        key_rows = list(csv.DictReader(f))
    cases: dict[str, dict[str, str]] = {}
    for row in key_rows:
        cases.setdefault(row["case_id"], {})[row["choice_label"].strip().upper()] = row["method"]

    with RESPONSES.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        response_rows = list(reader)
        question_columns = [c for c in (reader.fieldnames or []) if c.startswith("Kasus ")]
    if len(question_columns) != len(cases):
        raise ValueError(f"Jumlah pertanyaan ({len(question_columns)}) tidak sama dengan jumlah kasus ({len(cases)}).")

    case_ids = list(cases)
    tally = {case_id: Counter() for case_id in case_ids}
    valid = 0
    for row in response_rows:
        any_answer = False
        for case_id, column in zip(case_ids, question_columns):
            choice = (row.get(column) or "").strip().upper()
            if not choice:
                continue
            if choice not in cases[case_id]:
                raise ValueError(f"Pilihan tidak dikenal untuk {case_id}: {choice}")
            tally[case_id][cases[case_id][choice]] += 1
            any_answer = True
        valid += int(any_answer)

    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=["case_id", "mask_percent", *METHODS, "total_votes", "most_votes_method"])
        writer.writeheader()
        for case_id in case_ids:
            count = tally[case_id]
            pct = case_id.rsplit("_m", 1)[1]
            max_votes = max((count[m] for m in METHODS), default=0)
            winners = [m for m in METHODS if count[m] == max_votes and max_votes > 0]
            writer.writerow({"case_id": case_id, "mask_percent": pct, **{m: count[m] for m in METHODS}, "total_votes": sum(count.values()), "most_votes_method": "/".join(winners)})

    total_votes = Counter()
    lines = ["# Hasil survei realisme inpainting", "", f"Jumlah respons yang memiliki jawaban: **{valid}**.", "", "| Kasus | Mask | Telea | Navier–Stokes | LaMa | Pilihan terbanyak |", "|---|---:|---:|---:|---:|---|"]
    for case_id in case_ids:
        count = tally[case_id]
        total_votes.update(count)
        max_votes = max((count[m] for m in METHODS), default=0)
        winners = [m for m in METHODS if count[m] == max_votes and max_votes > 0]
        lines.append(f"| {case_id} | {case_id.rsplit('_m', 1)[1]}% | {count['telea']} | {count['navier_stokes']} | {count['lama']} | {', '.join(winners) if winners else 'Belum ada'} |")
    n_votes = sum(total_votes.values())
    lines.extend(["", "## Rekap seluruh pilihan", "", f"Total pilihan: **{n_votes}**.", "", "| Metode | Suara | Persentase |", "|---|---:|---:|"])
    for method in METHODS:
        share = (100 * total_votes[method] / n_votes) if n_votes else 0
        lines.append(f"| {method} | {total_votes[method]} | {share:.1f}% |")
    patterns = Counter(tuple((row.get(col) or "").strip().upper() for col in question_columns) for row in response_rows)
    repeated = max(patterns.values(), default=0)
    lines.extend(["", f"Catatan pencatatan: {repeated} dari {len(response_rows)} baris memiliki pola jawaban yang sama persis untuk 10 kasus. Ini dilaporkan apa adanya; pastikan respons berasal dari pengisian responden masing-masing sebelum menarik kesimpulan."])
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Respons: {valid}; hasil: {OUT_CSV.resolve()}; ringkasan: {OUT_MD.resolve()}")


if __name__ == "__main__":
    main()
