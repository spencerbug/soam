"""SM1-A-ANALYSIS-01. Read only stored predictions, trajectories and provenance."""
import csv
import hashlib
import itertools
import json
from pathlib import Path

import numpy as np

here = Path(__file__).resolve().parent
archive = here / 'archive'
get = lambda f: json.loads(f.read_text())
ledger = get(archive / 'ledger.json')
inventory, scores, fits, curves, pairs, prefix, mechanisms = [], [], [], [], [], [], []
costs, rolls, banks = {}, {}, {}
all_masks = np.array(list(itertools.combinations(range(16), 4)))
for name, meta in ledger['trials'].items():
    if meta['kind'] == 'bank':
        with np.load(archive / name / 'ordinary.npz') as a:
            bank = a['prediction'][::64]
            assert np.array_equal(bank[a['target_id']], a['prediction'])
            banks[(meta['root'],meta['load'])] = bank

for name, meta in ledger['trials'].items():
    p = archive / name
    result = get(p / 'result.json')
    row = result['cell']
    root, load, method, phase = [row[k] for k in ('root','load','method','phase')]
    costs[method, load] = result['resources']
    assert meta['status'] == 'complete'
    for file, sha in meta['artifacts'].items():
        assert hashlib.sha256((p / file).read_bytes()).hexdigest() == sha
    inventory.append([name, row['kind'], phase, meta['status'], result['cpu_seconds'],result['wall_seconds'],sum((p/f).stat().st_size for f in meta['artifacts'])])
    for mode,v in result['evaluations'].items():
        with np.load(p / (mode+'.npz')) as a:
            exact = a['erased_wrong']+a['visible_wrong']==0
            ids, masks = a['target_id'],a['mask_id']
            assert np.array_equal(ids,np.arange(load).repeat(64))
            s=v['scores']
            assert v['no_write'] and v['batch_size']==1
            assert int(exact.sum())==s['exact_hits']
            if phase != 'fixture':
                bank = banks[root,load]
                y=bank[ids]
                pred=a['prediction']
                wrong = (pred>=0)!=(y>0)
                erased = wrong[np.arange(len(wrong))[:,None],all_masks[masks]].sum(1)
                assert np.array_equal(a['erased_wrong'],erased)
                assert np.array_equal(a['visible_wrong'],wrong.sum(1)-erased)
                dist = ((pred[:,None]-bank[None])**2).sum(2)
                hits = ((dist==dist.min(1,keepdims=True)).sum(1)==1)&(dist.argmin(1)==ids)
                assert int(hits.sum())==s['identity_hits']
            hits = np.bincount(ids[exact],minlength=load)
            assert hits.tolist()==s['exact_hits_per_target']
            qualifies = s['exact_hits']>=.95*len(ids) and s['identity_hits']>=.95*len(ids) and (s['erased_errors']+s['visible_errors'])<=.01*16*len(ids) and hits.min()>=58
            assert bool(qualifies)==s['qualifies']
            scores.append([name,root, load,method,phase,mode,len(ids),int(exact.sum()),s['identity_hits'],s['bit_error'],s['erased_errors'],s['visible_errors'],int(hits.min()),int((hits<58).sum()),','.join(map(str,np.where(hits==hits.min())[0])),bool(qualifies),','.join(map(str,hits))])
            if phase=='screen':
                rolls[root,load,method,mode]=[ids,masks,exact,s,v]
    if result['fit']:
        f=result['fit']
        hist=f['history']
        selected=next(h for h in hist if h['update']==f['selected_update'])
        assert f['selected_update']==min(hist,key=lambda h:h['loss'])['update']
        for h in hist:
            curves.append([name,h['update'],h['loss'],h['exact_recall'],h['update']==f['selected_update']])
        writes=f['changed_parameter_elements']
        with np.load(p/'training.npz') as t:
            su=t['content_union']; counts=t['activity_min_max_sum']
            low=counts[:,:,:,0].min(axis=(0,1)); high=counts[:,:,:,1].max(axis=(0,1))
            unions=[int(su.min()),round(float(su.mean()),3),int(su.max())] if su.size else ['','','']
            vsets=[n for h in hist for n in h['validation_batch_content_union']]
            rc=t['route_counts']
            served=int(np.count_nonzero(rc))
        e=result['evaluations']['ordinary']
        ex=f['address_exploration']
        pj=result.get('jaccard',{})
        fits.append([name,root,load,method,phase,f['updates'],f['presentations'],f['distinct_records'],f['record_corpus_size'],f['selected_update'],selected['loss'],selected['exact_recall'],hist[-1]['loss'],hist[-1]['exact_recall'],f['historical_first_plateau'],f['historical_terminal_plateau'],*unions,served,max(vsets,default=0),e.get('content_population_union_over_screen',''),sum(v['outside_content_union'] for v in writes.values()),sum(v['changed'] for v in writes.values()),','.join(map(str,low)),','.join(map(str,high)),ex['flags'],ex['support_changed'],ex['rank_comparisons'],ex['mean_route_comparisons'],e.get('integer_rank_comparisons',0),pj.get('same'),pj.get('different'),pj.get('excess'),f['training_cpu_seconds'],f['validation_cpu_seconds'],result['evaluation_cpu_seconds']])
for root in (25112501,25112502):
    for m in (8,24):
        ids,mask,a,s,v = rolls[root,m,'modulated','ordinary']
        for (r,load,method,mode),(otherid,othermask,b,g,_) in rolls.items():
            if r!=root or load!=m or (method=='modulated' and mode=='ordinary'): continue
            assert np.array_equal(ids,otherid) and np.array_equal(mask,othermask)
            good=a&~b; bad=~a&b
            pairs.append([root,m,method,mode,int(good.sum()),int(bad.sum()),int(a.sum())-int(b.sum()),int((~a&~b).sum()),int((a&b).sum()),s['erased_errors']-g['erased_errors'],s['visible_errors']-g['visible_errors'],min(s['exact_hits_per_target'])-min(g['exact_hits_per_target']),','.join(map(str,np.bincount(ids[good],minlength=m))),','.join(map(str,np.bincount(ids[bad],minlength=m)))])
        for k in ('content_clamp','readout_suppression','route_derangement'):
            e=rolls[root,m,'modulated',k][4]
            mechanisms.append([root,m,k,e['scores']['exact_hits'],s['exact_hits']-e['scores']['exact_hits'],e['fraction_changed_content_sets'],e['activity']['content_nonzero']['mean']])
    for method in ('modulated','ordinary_sparse','frozen_address','RNN20','FF20','BANK'):
        ids,mask,a,_,_=rolls[root,8,method,'ordinary']
        ids2,mask2,b,_,_=rolls[root,24,method,'ordinary']
        b=b[:512]
        assert np.array_equal(ids,ids2[:512]) and np.array_equal(mask,mask2[:512])
        prefix.append([root,method,int(a.sum()),int(b.sum()),int((b&~a).sum()),int((a&~b).sum()),int(b.sum())-int(a.sum()),int(b.sum())-int(a.sum())>=-10])

def save(name,cols,data):
    with (here/name).open('x') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n'); w.writerow(cols.split()); w.writerows(data)
save('inventory.tsv','id kind phase status cpu_s wall_s artifact_B',inventory)
save('scores.tsv','id root load method phase mode queries exact identity BER erased_errors visible_errors worst_hits targets_below_58 hardest_target_ids qualifies per_target_hits',scores)
save('paired-cues.tsv','root load competitor mode repaired lost net both_wrong both_right delta_erased_errors delta_visible_errors delta_worst_hits repairs_by_target losses_by_target',pairs)
save('prefix.tsv','root method own8_hits prefix8_hits repairs losses net guard',prefix)
save('mechanisms.tsv','root load mode probe_hits drop_from_ordinary fraction_changed_sets mean_nonzero_content',mechanisms)
save('fits.tsv','id root load method phase updates presentations unique_records available_records selected_update selected_val_BCE selected_val_exact last_val_BCE last_val_exact first_plateau terminal_plateau train_union_min train_union_mean train_union_max storage_ever_selected validation_union_max screen_union outside_union_changes all_changes training_min_active_nonzero training_max_active_nonzero exploration_flags support_changed training_rank_comparisons diagnostic_rank_comparisons ordinary_rank_comparisons jaccard_same jaccard_other jaccard_excess training_cpu validation_cpu evaluation_cpu',fits)
save('curves.tsv','id update validation_BCE validation_exact selected',curves)
(here/'model-resources.json').write_text(json.dumps({m+':'+str(l):v for (m,l),v in costs.items()},indent=2,sort_keys=True)+'\n')
print('Read',len(inventory),'trials;',len(scores),'screen/probe receipts;',len(curves),'validation checkpoints.')
print('Independent ordinary/probe exact, maskwise and identity checks passed against per-root explicitly stored BANK responses under sealed predictions.')
