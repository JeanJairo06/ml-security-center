import ctypes
import hashlib
import json
import shutil
import sys
import time
from collections import Counter, defaultdict
from ctypes import wintypes
from pathlib import Path

root = Path(r"C:\WorkspaceTesis\ML_SQLi_XSS")
sys.path.insert(0, str(root))
import numpy as np
from threadpoolctl import threadpool_limits
from run_pilot import FIELD_LIMITS, MAX_REQUEST_BYTES
from src.contracts import CLASS_ORDER
from src.dataset import adapt_row, development_fold, load_train_groups
from src.estimator import LinearSVMEstimator
from src.representation import TextVectorizer
from src.training import DatasetRecord, fingerprint_records

ds = Path(r"C:\WorkspaceTesis\FI06_BenchmarkInputs\entrenamiento_original.jsonl")
mp = Path(r"D:\WorkSpaceTesis\OE2_Dataset\control\ASIGNACION_P4.csv")
ds_hash = "e12a7c2a4f0a1a049a831c42e8696267695226958f88f95710ab48dac7e977f3"
map_hash = "955c1298ae956cd028e86dbc2701894f7d4ffa3d642efcd35c68c63c997032d9"
GIB = 2**30

class MemoryStatus(ctypes.Structure):
    _fields_ = [('length', wintypes.DWORD), ('load', wintypes.DWORD)] + [
        (key, ctypes.c_ulonglong) for key in
        ('total','available','page_total','page_available','virtual_total','virtual_available','extended')
    ]

def available():
    status = MemoryStatus()
    status.length = ctypes.sizeof(status)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
        raise ctypes.WinError()
    return status.available

def peak_working_set():
    class Counters(ctypes.Structure):
        _fields_ = [('size',wintypes.DWORD),('faults',wintypes.DWORD)] + [
            (name,ctypes.c_size_t) for name in
            ('peak','current','peak_paged','paged','peak_nonpaged','nonpaged','pagefile','peak_pagefile')
        ]
    counters = Counters()
    counters.size = ctypes.sizeof(counters)
    if not ctypes.windll.psapi.GetProcessMemoryInfo(-1,ctypes.byref(counters),counters.size):
        raise ctypes.WinError()
    return counters.peak

def sha(path):
    with path.open('rb') as handle:
        return hashlib.file_digest(handle, 'sha256').hexdigest()

def write(path, data):
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
    tmp.replace(path)

def budget():
    free = available()
    if free < 4 * GIB or shutil.disk_usage(out).free < GIB:
        raise RuntimeError(f'Recursos insuficientes: {free / GIB:.3f} GiB de RAM disponible')
    return free

def rank(record):
    key = f'OE2-MET-09-v1.0|20261201|{record.sample_id}'
    return hashlib.sha256(key.encode('ascii')).digest(), record.sample_id

def subsample(train, source):
    buckets = defaultdict(list)
    for rec in train:
        buckets[rec.target.value, source[rec.sample_id]].append(rec)
    xss = sum(len(rr) for (label, _), rr in buckets.items() if label == 'xss')
    selected = set()
    for label in ('benign','sqli','xss'):
        strata = {k: v for k,v in buckets.items() if k[0] == label}
        total = sum(map(len,strata.values()))
        quota = xss if label == 'xss' else 2 * xss
        if not 0 < quota <= total:
            raise RuntimeError('Cuota imposible')
        alloc = {k: divmod(len(v) * quota,total) for k,v in strata.items()}
        count = {k: a for k,(a,_) in alloc.items()}
        for k in sorted(alloc,key=lambda k:(-alloc[k][1],k))[:quota-sum(count.values())]:
            count[k] += 1
        if min(count.values()) < 1:
            raise RuntimeError('Cuota sin cobertura de un estrato')
        for k, rr in strata.items():
            selected.update(rec.sample_id for rec in sorted(rr,key=rank)[:count[k]])
    result = [rec for rec in train if rec.sample_id in selected]
    assert Counter(rec.target.value for rec in result) == {'benign':2*xss,'sqli':2*xss,'xss':xss}
    return result

def metrics(m):
    diag = np.diagonal(m,axis1=-2,axis2=-1)
    rows = m.sum(axis=-1)
    cols = m.sum(axis=-2)
    return np.stack((m[...,1:,0].sum(axis=-1)/rows[...,1:].sum(axis=-1),
                     m[...,0,1:].sum(axis=-1)/rows[...,0],
                     diag[...,1]/rows[...,1],diag[...,2]/rows[...,2],
                     (2*diag/(rows+cols)).mean(axis=-1)),axis=-1)*100

class WeightedSVM(LinearSVMEstimator):
    def __init__(self, weights):
        super().__init__(regularization_c=1.0)
        self.weights = weights
    def _create_model(self):
        return super()._create_model().set_params(class_weight=self.weights)

def fit_branch(fit, ev, treatments):
    v = TextVectorizer(include_method=False, ngram_range=(3,3))
    train_matrix = v.fit_transform([r.request for r in fit])
    eval_matrix = v.transform([r.request for r in ev])
    targets = [r.target for r in fit]
    counts = Counter(target.value for target in targets)
    results = {}
    for label, alpha in treatments:
        start = time.monotonic()
        weights = None
        if alpha is not None:
            raw = {k:(len(fit)/(3*n))**alpha for k,n in counts.items()}
            avg = sum(raw[k]*n for k,n in counts.items())/len(fit)
            weights = {k: v/avg for k,v in raw.items()}
        model = WeightedSVM(weights)
        model.fit(train_matrix, targets)
        predictions = model.predict(eval_matrix)
        results[label] = dict(weights=weights, seconds=time.monotonic()-start,
                              pred=[CLASS_ORDER.index(p) for p in predictions])
    return dict(layout=v.layout_hash, fit_counts=counts, fit_hash=fingerprint_records(fit)),results

out = Path(sys.argv[1]).resolve()
out.mkdir(exist_ok=True)
start = time.monotonic()
initial = budget()
assert sha(ds) == ds_hash and sha(mp) == map_hash
groups = load_train_groups(mp,expected_sha256=map_hash,expected_rows=126969)
sources, records = {}, []
with ds.open('rb') as handle:
    for line in handle:
        row = json.loads(line)
        request,target = adapt_row(row,field_limits=FIELD_LIMITS,max_request_bytes=MAX_REQUEST_BYTES)
        sid = row['sample_id']
        assert sid not in sources
        sources[sid] = tuple(sorted(row['metadata']['sources']))
        records.append(DatasetRecord(sid,request,target))
assert sources.keys() == groups.keys() and len(records)==126969
folds = {g: development_fold(g) for g in set(groups.values())}
historical = next((root/'reports').glob('FI05_*'))
manifest = dict(ds03=ds_hash,p4=map_hash,runner=sha(Path(__file__)),folds=[],historical=historical.name,
                protocol=sha(Path('docs/OE2_Fase_2A_Protocolo_Desbalanceo_DS03.md')),
                dependencies={f.name:sha(f) for f in sorted((root/'src').glob('*.py'))})
assign = [folds[groups[r.sample_id]] for r in records]
plans = []
for j in range(5):
    ev=[r for r,k in zip(records,assign) if k==j]
    train=[r for r,k in zip(records,assign) if k!=j]
    sub=subsample(train,sources)
    historic=json.loads((historical/f'FI05-M02-R0-D-balanced-C1-B{j}.json').read_bytes())
    eh=fingerprint_records(ev)
    assert eh==historic['traceability']['evaluation_ids_sha256']
    assert {r.target for r in ev}==set(CLASS_ORDER)
    manifest['folds'].append(dict(fold=j,evaluation=eh,train=fingerprint_records(train),T0=fingerprint_records(sub)))
    plans.append((ev,train,sub))
manifest_path=out/'manifest.json'
if manifest_path.exists():
    assert json.loads(manifest_path.read_text(encoding='utf-8'))==manifest
else:
    write(manifest_path,manifest)
pin=sha(manifest_path)
print('Preflight PASS: cinco pliegues, cuotas T0 e IDs FI05',flush=True)
complete=[]
with threadpool_limits(limits=1):
    for j,(ev,train,sub) in enumerate(plans):
        data_file=out/f'fold-{j}.json'
        stamp=out/f'fold-{j}.sha256'
        if data_file.exists() or stamp.exists():
            assert data_file.exists() and stamp.exists() and stamp.read_text().strip()==sha(data_file)
            evidence=json.loads(data_file.read_text(encoding='utf-8'))
            assert evidence['manifest']==pin and evidence['fold']==j
            print(f'Pliegue {j+1}/5 recuperado',flush=True)
        else:
            free=budget()
            print(f'Pliegue {j+1}/5, RAM disponible {free/GIB:.2f} GiB',flush=True)
            a,res0=fit_branch(sub,ev,[('T0',None)])
            b,res1=fit_branch(train,ev,[('T1',None),('T2',0.5),('T3',1.0)])
            results=res0|res1
            evidence=dict(manifest=pin,fold=j,available_ram=free,subsample=a,original=b,results=results,
                          ids=[r.sample_id for r in ev],truth=[CLASS_ORDER.index(r.target) for r in ev])
            write(data_file,evidence)
            temp=stamp.with_suffix('.tmp')
            temp.write_text(sha(data_file)+'\n')
            temp.replace(stamp)
            print(f'Pliegue {j+1}/5 guardado',flush=True)
        assert evidence['ids']==[r.sample_id for r in ev]
        assert evidence['truth']==[CLASS_ORDER.index(r.target) for r in ev]
        complete.append(evidence)

# Multinomial draws across identical group confusion vectors are exactly
# equivalent to sampling individual components with replacement.
rng=np.random.default_rng(20261202)
replicas=np.zeros((20000,4,9),dtype=np.int64)
total=np.zeros((4,9),dtype=np.int64)
strata=defaultdict(lambda:np.zeros((4,9),dtype=np.int64))
for evidence in complete:
    by_group=defaultdict(lambda:np.zeros((4,9),dtype=np.int64))
    for i,(sid,y) in enumerate(zip(evidence['ids'],evidence['truth'])):
        for t in range(4):
            pred=evidence['results'][f'T{t}']['pred'][i]
            cell=3*y+pred
            by_group[groups[sid]][t,cell]+=1
            strata['+'.join(sources[sid])][t,cell]+=1
    vectors=np.array(list(by_group.values())).reshape(-1,36)
    unique,counts=np.unique(vectors,axis=0,return_counts=True)
    total+=vectors.sum(axis=0).reshape(4,9)
    draws=rng.multinomial(len(vectors),counts/len(vectors),size=len(replicas))
    replicas+=(draws@unique).reshape(-1,4,9)
m=metrics(total.reshape(-1,3,3))
dist=metrics(replicas.reshape(-1,4,3,3))
contrasts={}
for i in (2,3):
    direction=np.array([-1,1,1,1])
    point=(m[i,:4]-m[1,:4])*direction
    dif=(dist[:,i,:4]-dist[:,1,:4])*direction
    assert np.isfinite(dif).all()
    low,high=np.quantile(dif,[0.05/8,1-0.05/8],axis=0)
    accept=bool(point[0]>=0.25 and low[0]>0 and high[1]<=0.5 and min(low[2:])>=-1)
    violation=bool(low[1]>0.5 or max(0, int(high[2]<-1), int(high[3]<-1)))
    decision='aceptado' if accept else 'incumplimiento' if violation else 'sin magnitud requerida' if point[0]<0.25 else 'inconcluso'
    contrasts[f'T{i}']=dict(point=point.tolist(),lower=low.tolist(),upper=high.tolist(),decision=decision)
write(out/'summary.json',dict(matrices=total.reshape(-1,3,3).tolist(),metrics=m.tolist(),
     contrasts=contrasts,strata={k:v.reshape(-1,3,3).tolist() for k,v in strata.items()},
     initial_ram=initial,end_ram=available(),peak_working_set=peak_working_set(),seconds=time.monotonic()-start))
print('Resumen guardado',flush=True)


