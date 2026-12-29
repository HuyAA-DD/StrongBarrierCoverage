"""Launch only the eight new runs, keeping the previous pilot unchanged."""
import hashlib
import importlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import zlib

raw = Path(__file__).resolve().parent / 'result_seed42'
if len(sys.argv)==1:
    raw.mkdir()
    env = dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1')
    jobs = []
    for ds in ['gmm_300_0','300_0','gmm_100_0','100_0']:
        for name in ['optimized_nsga1'] + (['moead_exp','ps-moead-prob'] if ds.startswith('gmm') else []):
            with (raw/f'{name}_{ds}.log').open('x') as log:
                jobs.append(subprocess.Popen([sys.executable,'-Bu',__file__,name,ds],
                                             stdout=log,stderr=subprocess.STDOUT,env=env))
    status = [job.wait() for job in jobs]
    print(status)
    sys.exit(any(status))

name, ds = sys.argv[1:]
sys.path[:0] = ['algorithms','algorithms/optimzed-nsga']
sys.argv = [name+'.py',ds,'--seed','42','--run-end','1','--max-gen','10000',
            '--gamma','0.5','--beta','1.0','--k','2.0','--result-root',str(raw)]
if name=='optimized_nsga1':
    sys.argv.extend(['--tech','init,ops,hv'])
stats = dict(command=sys.argv,calls=0,initial=0,valid=0,
             seed=42 if name=='moead_exp' else zlib.crc32(f'42|{ds}|0'.encode()))
start = time.perf_counter()
mod = importlib.import_module(name)
stats['sha256'] = hashlib.sha256(Path(mod.__file__).read_bytes()).hexdigest()
owner = mod if name=='moead_exp' else mod.Problem
attr = 'solve' if name=='ps-moead-prob' else 'evaluate'
fn = getattr(owner,attr)
def track(*args):
    res = fn(*args)
    ok = (res.cv if attr=='solve' else res[2])==0
    stats['initial'] += int(stats['calls']<32 and ok)
    stats['valid'] += int(ok)
    stats['calls'] += 1
    if stats['calls']%32000==0:
        print(stats['calls'])
    return res
setattr(owner,attr,track)
mod.main()
stats.update(wall=time.perf_counter()-start,cpu=time.process_time())
assert stats['calls']==320032
(raw/f'{name}_{ds}.json').write_text(json.dumps(stats))
