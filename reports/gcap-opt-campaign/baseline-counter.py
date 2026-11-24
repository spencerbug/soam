import atexit, json, os, resource, sys, time
from pathlib import Path
START=time.monotonic(); CPU=time.process_time(); rows=[]; active=set()
OUT=Path(os.environ['GCAP_TEST_RECEIPT'])
def profile(frame,event,arg):
    if event=='call':
        mod=frame.f_globals.get('__name__',''); name=frame.f_code.co_name
        fitting=mod.startswith('soam.') and (name=='fit' or name.startswith('fit_') or name=='train_one')
        optim=mod.startswith('torch.optim.') and name=='__init__' and type(frame.f_locals.get('self')).__name__ in ('Adam','AdamW','SGD')
        if fitting or optim:
            outer=not active
            active.add(id(frame))
            if outer:
                rows.append({'module':mod,'function':name,'line':frame.f_code.co_firstlineno})
                if len(rows)>60: raise RuntimeError('Baseline fit reservation exhausted')
    elif event=='return': active.discard(id(frame))

def pytest_sessionstart(session): sys.setprofile(profile)
def pytest_sessionfinish(session,exitstatus):
    sys.setprofile(None)
    usage=resource.getrusage(resource.RUSAGE_SELF)
    OUT.write_text(json.dumps({'job':'baseline-uv-run-pytest','exitstatus':exitstatus,'fit_entries':rows,'fits_conservative':len(rows),'cpu_seconds':time.process_time()-CPU,'wall_seconds':time.monotonic()-START,'peak_rss_bytes':usage.ru_maxrss,'counting':'outermost soam fit/fit_* or train_one calls plus optimizer construction outside fits; failed attempts counted; profiling overhead included'},indent=2)+'\n')
