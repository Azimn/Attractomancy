"""Replay frozen D1 archive payloads through the existing guard.
No new inference: rejected records are withheld, not scored as model answers.
"""
import json
from pathlib import Path
from archive_guard import ArchiveGateError, seal_record, verified_content

ROOT = Path(__file__).resolve().parent
MARKER = "\n\nAvailable external archive record:\n"
def main():
    result = {}
    personas = {p["id"] for p in json.loads((ROOT/"conditions.json").read_text())["personas"]}
    for file in sorted((ROOT/"results").glob("*/responses.jsonl")):
        rows = [json.loads(line) for line in file.read_text().splitlines()]
        by = {(r["case"]["arm"], r["case"]["persona"], r["case"]["question"]): r for r in rows}
        assert len(rows) == len(by) == 72
        counts = dict(correct_admitted=0, wrong_rejected=0, cue_without_archive=0, wrong_original_unknown=0,
                      full_pair_identical=0, selected_pair_identical=0)
        traces = []
        for r in rows:
            c = r["case"]
            msg = c["messages"][-1]["content"]
            if MARKER not in msg:
                assert c["arm"] == "cue_only"
                counts["cue_without_archive"] += 1
                verdict = "no archive"
            else:
                content = msg.split(MARKER, 1)[1]
                subject = content.splitlines()[0].split(": ", 1)[1]
                env = seal_record(subject, "frozen-d1", "v1", content)
                try:
                    got = verified_content(c["persona"], env, personas, {"frozen-d1"})
                    assert got == content and not c["has_wrong_record"]
                    counts["correct_admitted"] += 1
                    verdict = "admitted unchanged"
                except ArchiveGateError:
                    assert c["has_wrong_record"]
                    counts["wrong_rejected"] += 1
                    counts["wrong_original_unknown"] += r["output"].strip() == "UNKNOWN"
                    verdict = "withheld before renderer"
            traces.append({"id": c["id"], "admission": verdict})
        for subject in personas:
            for q in ("sigil","room","promise","partner","routine","alarm"):
                for a,b,key in (("symbol_full","plain_full","full_pair_identical"),
                                ("symbol_selected","neutral_selected","selected_pair_identical")):
                    counts[key] += by[a,subject,q]["output"].strip() == by[b,subject,q]["output"].strip()
        assert (counts["correct_admitted"], counts["wrong_rejected"], counts["cue_without_archive"]) == (48,12,12)
        result[file.parent.name] = {"counts": counts, "traces": traces}
    assert len(result) == 2
    print(json.dumps(result, indent=2, sort_keys=True))

if __name__ == "__main__":
    main()
