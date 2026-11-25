"""Final coordinator accounting: receipts, inventories and conservative retained-file footprint."""
import json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
D=ROOT/'reports/sparse-modulation-campaign'
d=json.loads((D/'ledger.json').read_text())
ids=set();cpu=wall=0
for item in d['numerical_jobs']:
 assert item['id'] not in ids,item['id'];ids.add(item['id'])
 r=json.loads((D/item['receipt']).resolve().read_text())
 assert r['id']==item['id'] and r['status']=='complete',item['id']
 assert r['cpu_seconds']==item['cpu_seconds'] and r['execution_wall_seconds']==item['wall_seconds']
 cpu+=r['cpu_seconds'];wall+=r['execution_wall_seconds']
assert cpu<7200 and wall<14400
initial=[]
for t,expected in [('a',24),('b',26)]:
 r=json.loads((ROOT/f'reports/sparse-modulation-{t}/archive/ledger.json').read_text())
 assert all(x['status']=='complete' for x in r['trials'].values())
 n=sum(x['kind']!='bank' for x in r['trials'].values());assert n==expected;initial.append(n)
a=json.loads((ROOT/'reports/sparse-modulation-r2-a/archive/ledger.json').read_text())
assert a['status']=='complete' and a['fits']==0 and a['compilers']==0 and a['actual_calls']==27648
assert sum(initial)==d['fit_attempts']==50
prefixes=['reports/sparse-modulation-a','reports/sparse-modulation-b','reports/sparse-modulation-campaign','reports/sparse-modulation-r2-a','reports/sparse-modulation-r2-b','soam/sparse_modulation']
working={}
for root in [ROOT,ROOT.parent/'soam-sparse-a',ROOT.parent/'soam-sparse-b']:
 paths=set()
 for rel in prefixes:
  p=root/rel
  if p.exists(): paths.update(x for x in p.rglob('*') if x.is_file())
 for glob in ['test_sparse*.py','__pycache__/test_sparse*']:
  paths.update(x for x in (root/'tests').glob(glob) if x.is_file())
 paths.update(x for x in (root/'.pytest_cache').rglob('*') if x.is_file())
 working[str(root)]={'files':len(paths),'logical_file_bytes':sum(x.stat().st_size for x in paths)}
objects=subprocess.check_output(['git','rev-list','--objects','138d931..HEAD'],cwd=ROOT,text=True)
shas=sorted({x.split()[0] for x in objects.splitlines()})
sizes=subprocess.check_output(['git','cat-file','--batch-check=%(objecttype) %(objectsize)'],cwd=ROOT,text=True,input='\n'.join(shas)+'\n')
git_bytes=sum(int(x.split()[1]) for x in sizes.splitlines())
total=sum(x['logical_file_bytes'] for x in working.values())+git_bytes
assert total<1073741824
shared=json.loads((D/'initial-audit.json').read_text())
shared_cpu=shared['shared_controls_cpu_to_charge_each'];shared_wall=shared['shared_controls_wall_to_charge_each']
charged={t:{'fits':20 if t=='A' else 30,'cpu_seconds':0.,'wall_seconds':0.} for t in 'AB'}
verification={'cpu_seconds':0.,'wall_seconds':0.}
for x in d['numerical_jobs']:
 if 'JUDGE' in x['id']:
  verification['cpu_seconds']+=x['cpu_seconds'];verification['wall_seconds']+=x['wall_seconds'];continue
 if x['id'] in ['SM1-CHECK-01','SM1-COORD-AUDIT-01']:
  for v in charged.values():v['cpu_seconds']+=x['cpu_seconds']/2;v['wall_seconds']+=x['wall_seconds']/2
 else:
  t='A' if '-A-' in x['id'] else 'B';charged[t]['cpu_seconds']+=x['cpu_seconds'];charged[t]['wall_seconds']+=x['wall_seconds']
charged['A']['cpu_seconds']-=shared_cpu;charged['B']['cpu_seconds']+=shared_cpu
charged['A']['wall_seconds']-=shared_wall;charged['B']['wall_seconds']+=shared_wall
out={'fits':50,'initial_attempts':{'A':24,'B':26},'charged_research_resources':charged,'verification_resources_before_this_audit':verification,'completed_numerical_jobs_before_this_audit':len(ids),'cpu_seconds_before_this_audit':cpu,'summed_wall_seconds_before_this_audit':wall,'retained_working_files':working,'new_reachable_git_objects':len(shas),'new_git_object_uncompressed_bytes':git_bytes,'conservative_retained_footprint_bytes':total,'audit_revision':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'source_check':subprocess.check_output(['git','diff','--name-only','--diff-filter=M','138d931','--','soam','tests','scripts','pyproject.toml','uv.lock'],cwd=ROOT,text=True).strip(),'limits_pass':True,'limitations':'Footprint includes three working copies and uncompressed unique new Git objects (conservative overcount versus compressed/COW physical blocks), scoped experiment/source/test caches at this revision. Excludes unchanged historical checkout content and unknown OS caches. Audit receipt and final small closing documents/commit occur after this cutoff. Supervisor CPU/wall includes descendants; administrative planning/editing time is separate elapsed campaign time. RSS sampled every1s may miss peaks; sum of track peaks is conservative, not physical core isolation.'}
assert out['source_check']=='','Existing historical scientific source changed'
(D/'final-resource-audit.json').write_text(json.dumps(out,indent=2)+'\n')
print({k:out[k] for k in ['fits','completed_numerical_jobs_before_this_audit','cpu_seconds_before_this_audit','summed_wall_seconds_before_this_audit','conservative_retained_footprint_bytes','limits_pass']})
