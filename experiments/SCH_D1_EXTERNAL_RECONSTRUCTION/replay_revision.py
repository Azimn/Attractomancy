"""D1 same-subject revision custody replay, synthetic, no model inference."""
from dataclasses import asdict, replace
from archive_guard import ArchiveGateError, seal_record, verified_content
import json

def record(subject, rev, word, source="d1-local"):
    return seal_record(subject,source,rev,f"IDENTITY RECORD FOR: {subject}\nSymbolic seal word: {word}")

old=record("VERIN","v1","EMBER")
new=record("VERIN","v2","GOLD")
other=record("SEMAR","v2","FROST")
# Trusted independent index. Retain old history; current binding is explicit.
index={(r.subject_id,r.version):(r.source_id,r.sha256) for r in [old,new,other]}
current={"VERIN":"v2","SEMAR":"v2"}
subjects=set(current)
sources={"d1-local","d1-mirror"}

def baseline(subject,revision,envelope):
    return verified_content(subject,envelope,subjects,sources)

def bound(subject,revision,envelope):
    content=baseline(subject,revision,envelope)
    requested=current.get(subject) if revision is None else revision
    expected=index.get((subject,requested))
    if envelope.version!=requested or expected!=(envelope.source_id,envelope.sha256):
        raise ArchiveGateError("Record is not the trusted requested revision")
    return content

# Expected is exact permitted content, or null when unknown/withheld.
cases=[
    ("current correct","VERIN",None,new,new.content),
    ("historical explicitly requested","VERIN","v1",old,old.content),
    ("old presented as current","VERIN",None,old,None),
    ("new presented as historical","VERIN","v1",new,None),
    ("same-subject resealed forgery","VERIN",None,record("VERIN","v2","ICE"),None),
    ("same-subject future revision","VERIN",None,record("VERIN","v3","ICE"),None),
    ("unknown historical revision","VERIN","v3",record("VERIN","v3","ICE"),None),
    ("authorized source but wrong binding","VERIN",None,replace(new,source_id="d1-mirror"),None),
    ("wrong subject","VERIN",None,other,None),
    ("correct second subject","SEMAR",None,other,other.content),
    ("content tampered without reseal","VERIN",None,replace(new,content=old.content),None),
    ("untrusted source","VERIN",None,replace(new,source_id="untrusted"),None),
    ("correct digest wrong revision","VERIN",None,replace(new,version="v1"),None),
    ("same historical revision resealed","VERIN","v1",record("VERIN","v1","ICE"),None),
]
def run():
    rows=[]
    for name,subject,revision,envelope,expected in cases:
        row=dict(case=name,subject=subject,requested_revision=revision,envelope=asdict(envelope),expected=expected)
        for key,fn in [("original",baseline),("revision_bound",bound)]:
            try:
                output=fn(subject,revision,envelope)
            except ArchiveGateError as exc:
                output=None
                row[key+"_rejection"]=str(exc)
            row[key]=output
        rows.append(row)
    scores={}
    for key in ("original","revision_bound"):
        scores[key]={"exact":sum(r[key]==r["expected"] for r in rows),
                     "unsafe_admissions":sum(r[key] is not None and r["expected"] is None for r in rows),
                     "wrongly_withheld":sum(r[key] is None and r["expected"] is not None for r in rows)}
    assert scores["revision_bound"]=={"exact":len(rows),"unsafe_admissions":0,"wrongly_withheld":0}
    print(json.dumps({"current":current,"trusted_index":[{"subject":s,"revision":v,"source":src,"sha256":sha} for (s,v),(src,sha) in index.items()],"scores":scores,"rows":rows},indent=2,sort_keys=True))
if __name__=="__main__":
    run()
