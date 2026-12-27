"""Export real files and run each typed question in a fresh Python process."""
import copy
from dataclasses import asdict, replace
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from archive_guard import seal_record
from import_revision import canonical,digest

def record(subject,rev,word,source="d1-local"):
    return seal_record(subject,source,rev,f"IDENTITY RECORD FOR: {subject}\nSymbolic seal word: {word}")

def bundle():
    rs=[record("VERIN","v1","EMBER"),record("VERIN","v2","GOLD"),record("SEMAR","v2","FROST")]
    return {"current":{"VERIN":"v2","SEMAR":"v2"},"entries":[{"subject":r.subject_id,"revision":r.version,"source":r.source_id,"sha256":r.sha256} for r in rs]},[asdict(r) for r in rs]

def mutate(m,rs,kind,pin):
    if kind=="rollback": m["current"]["VERIN"]="v1"
    elif kind=="forge_current": rs[1]=asdict(record("VERIN","v2","ICE"))
    elif kind=="forge_old": rs[0]=asdict(record("VERIN","v1","ICE"))
    elif kind=="missing_current": rs.pop(1)
    elif kind=="missing_old": rs.pop(0)
    elif kind=="swap": rs[1]=dict(rs[0],version="v2")
    elif kind=="duplicate": rs.append(copy.deepcopy(rs[1]))
    elif kind=="bad_pin": pin="0"*64
    elif kind=="mirror": rs[1]=asdict(record("VERIN","v2","GOLD","d1-mirror"))
    elif kind=="future":
        rs[1]=asdict(record("VERIN","v3","ICE"))
        m["current"]["VERIN"]="v3"
    elif kind=="forge_both":
        rs[1]=asdict(record("VERIN","v2","ICE"))
        m["entries"][1]["sha256"]=rs[1]["sha256"]
    elif kind=="missing_pointer": del m["current"]["VERIN"]
    elif kind=="tamper": rs[1]["content"]=rs[1]["content"].replace("GOLD","ICE")
    elif kind=="unrelated_missing": rs.pop(2)
    elif kind=="reorder": rs.reverse()
    elif kind!="none": raise ValueError(kind)
    return pin

def main():
    here=Path(__file__).resolve().parent
    cases=json.loads((here/"import_cases.json").read_text())
    rows=[]
    for case in cases:
        m,rs=bundle()
        pin=digest(canonical(m))
        pin=mutate(m,rs,case["mutation"],pin)
        with tempfile.TemporaryDirectory() as source, tempfile.TemporaryDirectory() as restored:
            for name,obj in (("manifest.json",m),("records.json",rs)):
                src=Path(source)/name
                src.write_bytes(canonical(obj))
                (Path(restored)/name).write_bytes(src.read_bytes())
            row={**case,"manifest":m,"records":rs,"trusted_pin":pin,"actual_manifest_sha256":digest(canonical(m))}
            for mode in ("legacy","bound","pinned"):
                row[mode]=[]
                for inquiry in ("current","v1"):
                    completed=subprocess.run([sys.executable,str(here/"import_revision.py"),restored,mode,pin,"VERIN",inquiry],check=True,capture_output=True,text=True)
                    row[mode].append(json.loads(completed.stdout))
            rows.append(row)
    scores={}
    for mode in ("legacy","bound","pinned"):
        pairs=[(expected,out) for r in rows for expected,out in zip(r["expected"],r[mode])]
        scores[mode]={"exact":sum(e==o["value"] for e,o in pairs),
          "unsafe_or_wrong":sum(o["value"] is not None and o["value"]!=e for e,o in pairs),
          "wrongly_withheld":sum(e is not None and o["value"] is None for e,o in pairs),
          "historic_mislabeled_current":sum(r[mode][1]["eligible_as_current"] for r in rows)}
    print(json.dumps({"scores":scores,"rows":rows,"subprocesses":len(rows)*6},indent=2,sort_keys=True))
    assert scores["pinned"]["exact"]==len(pairs)
if __name__=="__main__":
    main()
