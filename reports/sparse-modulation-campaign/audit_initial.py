"""Coordinator source/data/resource audit only; no model evaluation or fitting."""
import hashlib,json
from pathlib import Path
base=Path('/Users/spencerneilan/workspace')
archives={t:base/f'soam-sparse-{t.lower()}'/f'reports/sparse-modulation-{t.lower()}/archive' for t in 'AB'}
ledgers={t:json.loads((p/'ledger.json').read_text()) for t,p in archives.items()}
assert ledgers['A']['source']['fingerprint']==ledgers['B']['source']['fingerprint']=='dc659e6916287b00ad8101994b0305b36ea604625f35b2f4324f74311e57f317'
configs=[{k:v for k,v in d['config'].items() if k!='fixture_root'} for d in ledgers.values()]
assert configs[0]==configs[1]
rows={};counts={};artifact_bytes={};verified_files=0
for t,d in ledgers.items():
 assert all(x['status']=='complete' for x in d['sessions'])
 assert d['repeat_neural'] is True
 if t=='B': assert d['repeat_compiler'] is True
 assert len(d['trials'])==len(d['inventory'])
 rows[t]=[]
 for trial in d['trials'].values():
  assert trial['status']=='complete'
  folder=archives[t]/trial['id']
  for rel,expected in trial['artifacts'].items():
   assert hashlib.sha256((folder/rel).read_bytes()).hexdigest()==expected,(trial['id'],rel)
   verified_files+=1
  r=json.loads((folder/'result.json').read_text());assert r['source_fingerprint']==d['source']['fingerprint']
  rows[t].append(r)
 counts[t]={'fits':sum(r['cell']['kind']!='bank' for r in rows[t]),'scientific_neural':sum(r['cell']['kind']=='neural' and r['cell']['phase']=='screen' for r in rows[t]),'bank':sum(r['cell']['kind']=='bank' for r in rows[t]),'compiler':sum(r['cell']['kind']=='compiler' for r in rows[t])}
 artifact_bytes[t]=sum(p.stat().st_size for p in archives[t].rglob('*') if p.is_file())
shared=[]
for r in rows['A']:
 c=r['cell']
 if c['phase']=='screen' and c['method'] in ['RNN20','FF20','BANK']:
  b=next(x for x in rows['B'] if x['cell']['phase']=='screen' and x['cell']['root']==c['root'] and x['cell']['load']==c['load'] and x['cell']['method']=='B-competitive')
  for key in ['bank_hash','screen_cues_hash','queries','batch_size']:
   assert r['evaluations']['ordinary'][key]==b['evaluations']['ordinary'][key],(c,key)
  assert r['evaluations']['ordinary']['no_write'] and b['evaluations']['ordinary']['no_write']
  shared.append({'id':c['id'],'fits':int(c['kind']=='neural'),'cpu_seconds':r['cpu_seconds'],'wall_seconds':r['wall_seconds'],'source_commit':r['source_commit'],'artifact_dir':str(archives['A']/c['id'])})
assert sum(r['fits'] for r in shared)==8 and len(shared)==12
out={'valid':True,'fits':sum(x['fits'] for x in counts.values()),'counts':counts,'verified_artifact_files':verified_files,'source_fingerprint':ledgers['A']['source']['fingerprint'],'generating_commits':{t:d['source']['commit'] for t,d in ledgers.items()},'shared_controls':shared,'shared_controls_cpu_to_charge_each':sum(x['cpu_seconds'] for x in shared)/2,'shared_controls_wall_to_charge_each':sum(x['wall_seconds'] for x in shared)/2,'archive_bytes':artifact_bytes,'limitations':'Hash/source/data audit only. Scientist conclusions and independent judge checks pending; no independent empirical replication.'}
Path('reports/sparse-modulation-campaign/initial-audit.json').write_text(json.dumps(out,indent=2)+'\n')
print({k:out[k] for k in ['valid','fits','counts','verified_artifact_files','archive_bytes']})
