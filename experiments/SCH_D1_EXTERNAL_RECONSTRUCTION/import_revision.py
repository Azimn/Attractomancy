"""Synthetic D1 read-only restore; trusted manifest digest supplied separately."""
import argparse
import hashlib
import json
from pathlib import Path
from archive_guard import ArchiveEnvelope, ArchiveGateError, verified_content

def canonical(obj):
    return (json.dumps(obj,sort_keys=True,separators=(",",":"))+"\n").encode()

def digest(data):
    return hashlib.sha256(data).hexdigest()

def read_query(folder, subject, revision, mode, pin):
    manifest_bytes=(folder/"manifest.json").read_bytes()
    if mode=="pinned" and digest(manifest_bytes)!=pin:
        raise ArchiveGateError("Manifest does not match separately trusted digest")
    manifest=json.loads(manifest_bytes)
    records=json.loads((folder/"records.json").read_bytes())
    current=manifest["current"]
    requested=current.get(subject) if revision is None else revision
    candidates=[r for r in records if (r["subject_id"],r["version"])==(subject,requested)]
    if not candidates or (mode!="legacy" and len(candidates)!=1):
        raise ArchiveGateError("Missing or ambiguous record")
    envelope=ArchiveEnvelope(**candidates[0])
    content=verified_content(subject,envelope,set(current),{"d1-local","d1-mirror"})
    if mode!="legacy":
        matching=[e for e in manifest["entries"] if (e["subject"],e["revision"])==(subject,requested)]
        if len(matching)!=1 or (matching[0]["source"],matching[0]["sha256"])!=(envelope.source_id,envelope.sha256):
            raise ArchiveGateError("Record differs from trusted revision binding")
    # Fixed synthetic query interface; not natural-language or inference.
    value=content.split("Symbolic seal word: ",1)[1]
    return {"value":value,"revision":requested,"kind":"current" if revision is None else "historical",
            "eligible_as_current":revision is None}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("folder",type=Path)
    p.add_argument("mode",choices=["legacy","bound","pinned"])
    p.add_argument("pin")
    p.add_argument("subject")
    p.add_argument("revision")
    a=p.parse_args()
    try:
        result=read_query(a.folder,a.subject,None if a.revision=="current" else a.revision,a.mode,a.pin)
    except (ArchiveGateError,KeyError,TypeError,ValueError,OSError) as exc:
        result={"value":None,"eligible_as_current":False,"rejection":str(exc)}
    print(json.dumps(result,sort_keys=True))

if __name__=="__main__":
    main()
