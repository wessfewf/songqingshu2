"""Isolated regression checks for the adapted read-only manuscript audit helper."""
from pathlib import Path
import copy
import hashlib
import importlib.util
import json
import shutil
import tempfile

ROOT=Path(__file__).resolve().parent.parent
SCRIPT=ROOT/'.agents/skills/yitian-text-audit/scripts/audit_manifest.py'
spec=importlib.util.spec_from_file_location('neighbor_audit',SCRIPT)
mod=importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
results=[]

def record(name, condition):
    if not condition:
        raise AssertionError(name)
    results.append({'test':name,'passed':True})

actual=mod.prepare(ROOT)
manifest=json.loads((ROOT/'正文/manifest.json').read_text())
record('actual_repo_manifest_prepare',actual['project']=='wessfewf/songqingshu2' and len(actual['chapters'])==len(manifest['chapters']))

with tempfile.TemporaryDirectory(prefix='songqingshu2-audit-test-') as td:
    root=Path(td)
    paths=set(mod.SOURCE_PATHS)|{row['path'] for row in manifest['chapters']}
    for p in paths:
        source=ROOT/p
        if source.is_file():
            dest=root/p;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,dest)
    initial={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in paths if (root/p).is_file()}
    state=mod.prepare(root,start=1,end=2,batch_size=1)
    out=mod.verify(root,state)
    record('prepared_remains_unread',out['structure_ok'] and not out['recorded_complete'] and out['recorded_reviewed_chapters']==0)
    record('incomplete_cannot_report_complete',not mod.verify(root,state,True)['structure_ok'])
    text=mod.read_chapter(root,state,1)
    record('read_returns_full_numbered_chapter',len(text.splitlines())==state['chapters'][0]['line_count']+1)
    wrong=copy.deepcopy(state);wrong['chapters'][0]['sha256']='0'*64
    record('stale_chapter_hash_rejected',not mod.verify(root,wrong)['structure_ok'])
    wrong=copy.deepcopy(state);wrong['sources']['AGENTS.md']='0'*64
    record('stale_dependency_rejected',not mod.verify(root,wrong)['structure_ok'])
    wrong=copy.deepcopy(state);wrong['chapters'][0]['read_status']='reviewed';wrong['chapters'][0]['read_ranges']=[[1,1]];wrong['chapters'][0]['review_note']='TEST ONLY incomplete range'
    record('partial_read_not_reviewed',not mod.verify(root,wrong)['structure_ok'])
    wrong=copy.deepcopy(state);wrong['chapters'][0]['read_ranges']=[[True,2]]
    record('boolean_line_number_rejected',not mod.verify(root,wrong)['structure_ok'])
    good=copy.deepcopy(state)
    for row in good['chapters']:
        row['read_status']='reviewed';row['read_ranges']=[[1,row['line_count']]];row['review_note']='TEST ONLY: synthetic coverage record, not a real manuscript review.'
    checked=mod.verify(root,good,True)
    record('complete_record_still_not_semantic_certification',checked['structure_ok'] and checked['recorded_complete'] and checked['semantic_review_certified'] is False)
    row=state['chapters'][0];quote=(root/row['path']).read_text().splitlines()[0]
    finding={'id':'TEST-001','severity':'P2','status':'suggestion','issue':'TEST ONLY quote validation','evidence':[{'path':row['path'],'sha256':row['sha256'],'line_start':1,'line_end':1,'quote':quote}]}
    good=copy.deepcopy(state);good['findings']=[finding]
    record('actual_quote_and_hash_accepted',mod.verify(root,good)['structure_ok'])
    wrong=copy.deepcopy(good);wrong['findings'][0]['evidence'][0]['quote']='THIS IS NOT A QUOTE FROM THE CHAPTER'
    record('fabricated_quote_rejected',not mod.verify(root,wrong)['structure_ok'])
    wrong=copy.deepcopy(good);wrong['findings'][0]['evidence'][0]['path']='../outside.md'
    record('external_evidence_path_rejected',not mod.verify(root,wrong)['structure_ok'])
    wrong=copy.deepcopy(state);wrong['project']='yitian2'
    record('legacy_project_state_rejected',not mod.verify(root,wrong)['structure_ok'])
    after={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in initial}
    record('audit_helper_read_only',after==initial)

print(json.dumps({'passed':len(results),'actual_repo_chapters':len(actual['chapters']),'tests':results,'limits':'Synthetic regression checks do not certify actual full-manuscript reading or literary/original-canon accuracy.'},ensure_ascii=False,indent=2))
