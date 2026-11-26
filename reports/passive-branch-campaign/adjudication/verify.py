from pathlib import Path
import hashlib, json
import numpy as np

ROOT = Path('/Users/spencerneilan/workspace/soam/reports')
campaign = ROOT / 'passive-branch-campaign'
read = lambda path: json.loads(path.read_text())
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
def arrays(path):
    with np.load(path) as data:
        return dict(data)
def eq(a,b):
    np.testing.assert_array_equal(a,b)
def near(a,b):
    np.testing.assert_allclose(a,b,rtol=1e-12,atol=1e-12)
def symbols(s):
    return np.where(s.any(-1), s.argmax(-1)+1, 0)
def metric(out,truth):
    err=(out>=0)!=truth
    wrong=err.any(-1)
    accept=np.abs(out).min(-1)>=0.5
    return [int(i) for i in ((~wrong).sum(),err.sum(),accept.sum(),(wrong&accept).sum())]

def trace(arm,dag,q,c,z,o,pref,param,e):
    def edge(node,parent):
        assert parent in dag[node]['parents'], (node,parent)
    edge('error','G2.decision')
    edge('error','truth')
    edge('G2.decision','G2.feature_mix')
    p=o['prefix_idx'][q]
    h=o['h'][q]
    obs=o['x'][p]+h
    known=obs.any(-1)
    free=np.flatnonzero(~known)
    late=np.flatnonzero(h.any(-1))
    w=param['W'].reshape(16,4,64)
    fields=w[free]@obs.flatten()
    ranking=np.argsort(-fields,axis=1,kind='stable')
    ordered=np.take_along_axis(fields,ranking,axis=1)
    k=np.argmin(ordered[:,0]-ordered[:,1])
    pivot=free[k]
    eq(z['pivot'][q],pivot)
    eq(z['categories'][q],ranking[k,:2])
    eq(z['seed_fields'][q,free],fields)
    scores=[]
    outs=[]
    for l in range(2):
        n=f'G2.{l}.'
        edge(n+'clamp','G2.observed')
        assert (f'G1.{l}.sweep2' in dag[n+'clamp']['parents']) == (arm=='a')
        s=pref['terminal'][p,l].copy() if arm=='a' else np.zeros_like(obs)
        s[known]=obs[known]
        eq(symbols(s),z['preseed'][q,l])
        edge(n+'seed',n+'clamp')
        s[pivot]=np.eye(4)[ranking[k,l]]
        eq(symbols(s),z['states'][q,l,0])
        for t in range(2):
            edge(n+f'sweep{t+1}',n+('seed' if t==0 else 'sweep1'))
            for g in (free if l==0 else free[::-1]):
                f=w[g]@s.flatten()
                eq(f,z['visit_fields'][q,l,t,g])
                best=f.argmax()
                if (f==f[best]).sum()==1 and f[best]>max(0,f@s[g]):
                    s[g]=np.eye(4)[best]
            eq(symbols(s),z['states'][q,l,t+1])
        eq(s,z['terminal'][q,l])
        withheld=s.copy()
        withheld[late]=0
        fs=w[late]@withheld.flatten()
        eq(fs,z['support_fields'][q,l])
        scores.append(sum(f[a]-max(np.delete(f,a)) for f,a in zip(fs,h[late].argmax(-1))))
        edge(n+'drive',n+'sweep2')
        drive=(s.flatten()@param['D']).reshape(2,16)
        near(drive,z['drive'][q,l])
        state=np.zeros_like(drive)
        for t in range(4):
            edge(n+f'f{t+1}',n+f'f{t}')
            field=2*drive+np.einsum('cij,cj->ci',param['R'],state)
            near(field,z['feature_fields'][q,l,:,t])
            state=np.tanh(field)
            near(state,z['feature_states'][q,l,:,t+1])
        edge('G2.feature_mix',n+'f4')
        outs.append(state)
    eq(scores,z['scores'][q])
    weights=(scores==np.max(scores)).astype(float)
    weights/=weights.sum()
    eq(weights,z['weights'][q])
    output=np.einsum('l,lcb->cb',weights,outs)
    near(output,z['mixed_features'][q])
    truth=e['payloads'][e['member'][q],c]>0
    bits=np.flatnonzero((output[c]>=0)!=truth)
    assert len(bits) and min(abs(output[c]))>=.5
    b=bits[0]
    print('TRACE',arm,int(q),int(c),'prefix',int(p),'late',late.tolist(),'symbols0',h[late].argmax(-1).tolist(),'pivot',int(pivot),'scores',scores,'weights',weights.tolist(),'wrong',bits.tolist(),'minabs',float(min(abs(output[c]))),'bit',int(b),'lane0fields',z['feature_fields'][q,0,c,:,b].tolist(),'truth',bool(truth[b]))

lock=read(campaign/'joint-lock.json')
for arm,sub in lock['submissions'].items():
    base=ROOT/f'passive-branch-{arm}'
    for name,digest in sub['files'].items():
        assert sha(base/name)==digest
    inv=read(base/'raw-manifest.json')
    for name,record in inv.get('files',inv).items():
        assert sha(base/name)==record['sha256']
for i in range(1,5):
    bank=f'PB1-bank{i:02}'
    shared=campaign/'shared'/bank
    e=arrays(shared/'evaluator.npz')
    o=arrays(shared/'observations.npz')
    control=arrays(shared/'controls.npz')
    truth=e['payloads'][e['member']]>0
    res=e['stratum']==0
    eq(res.sum(),128)
    eq(metric(control['clean_features'],e['payloads']>0),[32,0,32,0])
    print(bank,'lookup R/A',metric(control['kv_final_features'][res],truth[res]),metric(control['kv_final_features'][~res],truth[~res]))
    rights={}
    for arm in ('a','b'):
        raw=ROOT/f'passive-branch-{arm}'/'raw'/f'PB1-{arm.upper()}-D'
        src=raw/bank
        seal=read(src/'seal.json')
        assert sha(shared/'receipt.json')==seal['shared_receipt_sha256']
        assert sha(src/'terminal.npz')==seal['terminal_sha256']
        eq(np.load(src/'counts.npy'),[256,1024,4096,1024,512,4096])
        z=arrays(src/'terminal.npz')
        out=z['mixed_features']
        ok=((out>=0)==truth).all(-1)
        rights[arm]=ok[res]
        wrong=(np.abs(out).min(-1)>=.5)&~ok
        index=read(src/'errors.json')
        assert {(v['q'],v['context']) for v in index}==set(map(tuple,np.argwhere(wrong)))
        print(arm,'R/A',metric(out[res],truth[res]),metric(out[~res],truth[~res]))
        if i==2:
            q,c=np.argwhere(wrong & res[:,None])[0]
            trace(arm,read(raw/'dag.json'),q,c,z,o,arrays(shared/'prefix.npz'),arrays(shared/'parameters.npz'),e)
    a,b=rights.values()
    print('repair/loss/worst',int((a&~b).sum()),int((~a&b).sum()),int((a.astype(int)-b).reshape(16,-1).sum(1).min()))
print('PASS; one two-lane G2 episode per arm, both contexts; zero fits or project kernel calls.')
