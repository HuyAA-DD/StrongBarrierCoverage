"""Rebuild the optimized NSGA pilot with the same six methods for every instance."""
from pathlib import Path
import csv
import json
import math
import os

import numpy as np
import pygmo as pg

os.environ.setdefault('MPLCONFIGDIR', '/tmp/mpl_rdc_pilot')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

out = Path(__file__).resolve().parent
previous = out.parent / 'codex pilot' / 'result_03718d38_seed42'
algos = {
    'nsga_opt': ('optimized_nsga1', 'Optimized NSGA1'),
    'nsga': ('nsga_exp', 'RDC-NSGA-II'),
    'moead': ('moead_exp', 'RDC-MOEA/D'),
    'weak_decoder': ('common_decoder', 'Common-Radius'),
    'mixed_var_nsga': ('mixed-var-nsga', 'Direct NSGA-II'),
    'ps_moead_prob': ('ps-moead-prob', 'PS-MOEA/D-Prob'),
}
colors = ['#c43934','#153660','#dd8a15','#878c91','#8859a2','#00826c']


def minimum(x, r):
    """Independent analytic infimum for k=2, beta=1 on [0,1000]."""
    x, r = x[r > 0], r[r > 0]
    edges = np.unique(np.clip(np.r_[0,1000,x-r,x+r,x-2*r,x+2*r],0,1000))
    low = 1.
    for a,b in zip(edges[:-1],edges[1:]):
        t = (a+b)/2
        d = abs(t-x)
        if (d <= r).any():
            continue
        left = (d <= 2*r) & (x < t)
        right = (d <= 2*r) & (x > t)
        p = np.exp(x[left]+r[left]-a).sum()
        q = np.exp(b-x[right]+r[right]).sum()
        z = math.exp(a-b)
        low = min(low, p+q*z, q+p*z)
        if p >= q*z and q >= p*z:
            low = min(low, 2*math.sqrt(p*q*z))
    return low


def nd(F):
    F = np.unique(F, axis=0)
    return F[pg.non_dominated_front_2d(F)] if len(F)>1 else F


def hv(F):
    F = F[(F <= 1.1).all(axis=1)]
    if not len(F):
        return 0.
    value = pg.hypervolume(F).compute([1.1,1.1])
    ordered = F[np.argsort(F[:,0])]
    widths = np.diff(np.r_[ordered[:,0],1.1])
    heights = 1.1-np.minimum.accumulate(ordered[:,1])
    assert abs(value-widths@heights)<1e-9
    return value


def scores(F, ref):
    if not len(F):
        return 0., np.nan, np.nan
    igd = np.linalg.norm(ref[:,None]-F,axis=2).min(axis=1).mean()
    delta = np.nan
    if len(F)>=3:
        dist = np.linalg.norm(np.diff(F,axis=0),axis=1)
        ends = np.linalg.norm(F[[0,-1]]-ref[[0,-1]],axis=1).sum()
        delta = (ends+abs(dist-dist.mean()).sum())/(ends+dist.sum())
    return hv(F), igd, delta


def save(name, rows):
    with (out/name).open('w',newline='') as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def fetch(ds, algo, x):
    new = algo=='nsga_opt' or (ds.startswith('gmm_') and algo in ('moead','ps_moead_prob'))
    root = out/'result_seed42' if new else previous
    stem = f'{algo}_{ds}_0'
    meta = json.loads((root/f'{algos[algo][0]}_{ds}.json').read_text())
    if new:
        calls, seed, init = meta['calls'], meta['seed'], meta['initial']
    elif algo in ('ps_moead_prob','mixed_var_nsga'):
        with (root/f'{algo}_runs.csv').open() as file:
            log, = [row for row in csv.DictReader(file) if row['dataset']==ds]
        calls, seed, init = int(log['evaluations']), int(log['seed']), int(log['initial_feasible'])
    else:
        calls, seed, init = meta['calls'], 42, meta['initial']
    assert calls == 320032
    F = np.loadtxt(root/'pareto'/algo/(stem+'.csv'),delimiter=',',ndmin=2).reshape(-1,2)
    R = [np.array(json.loads(row)) for row in (root/'r'/algo/(stem+'.txt')).read_text().splitlines()]
    assert len(R)==len(F)
    lows = []
    for idx, ((f1,f2), r) in enumerate(zip(F,R),1):
        assert len(r)==len(x) and (r>=0).all() and (r<=500).all()
        assert f1==np.count_nonzero(r)
        if algo=='mixed_var_nsga':
            activation = (root/'u'/algo/(stem+'.txt')).read_text().splitlines()[idx-1]
            assert np.array_equal(json.loads(activation),r>0)
        assert abs(f2-np.sum(0.5*r*r+r+1-(1+2*r)*np.exp(-r)))<1e-6
        lows.append(minimum(x,r))
        audit.append(dict(instance=ds,algorithm=algo,row=idx,f1=f1,f2=f2,
                          min_I_capped_at_1=lows[-1],coverage_violation_flag=int(lows[-1]<0.5-1e-9),
                          effective_u=''.join(map(str,(r>0).astype(int))),radii=json.dumps(r.tolist())))
    assert min(lows,default=1)>=0.5-1e-9, stem
    trace = np.loadtxt(root/'f'/algo/(stem+'.csv'),skiprows=1).reshape(10000,32,2)
    ok = np.isfinite(trace).all(axis=2) & (trace[:,:,0]<=len(x))
    assert np.allclose(trace[-1][ok[-1]],F)
    front = nd(F)
    record = dict(instance=ds,algorithm=algo,source="new" if new else "previous",run=0,seed=seed,evaluations=calls,
                  cpu_s=round(meta['cpu'],3),wall_s=round(meta['wall'],3),
                  initial_feasible=init,min_feasible_after_selection=ok.sum(axis=1).min(),
                  final_feasible=len(F),feasible_run=int(bool(len(F))),
                  min_intensity_capped_at_1=min(lows,default=np.nan),unique=len(np.unique(F,axis=0)),
                  nd=len(front),f1_min=front[:,0].min(),f1_max=front[:,0].max(),energy_min=front[:,1].min())
    for limit in (5,10,20,40,60):
        within = front[front[:,0]<=limit,1]
        record[f'energy_at_most_{limit}'] = min(within,default='')
    return record,front,trace,ok


summary,points,curve,audit = [],[],[],[]
for folder,datasets,methods,filename in [
    ('uniform',('100_0','300_0'),list(algos),'pilot.png'),
    ('gmm',('gmm_100_0','gmm_300_0'),list(algos),'pilot_gmm.png'),
]:
    palette = [colors[list(algos).index(a)] for a in methods]
    fig,axes = plt.subplots(2,2,figsize=(12,8))
    for col,ds in enumerate(datasets):
        x = np.loadtxt(f'dataset/{folder}/{ds}.txt')
        runs = [fetch(ds,a,x) for a in methods]
        pool = np.vstack([s[1] for s in runs])
        ref = nd(pool)
        def normalize(F):
            return (F-ref.min(axis=0))/np.ptp(ref,axis=0)
        ax, line = axes[:,col]
        ax.plot(*ref.T, color='#9cacc1', lw=1,ls='--',zorder=0)
        for (rec,F,T,ok),color in zip(runs,palette):
            norm = normalize(F)
            rec['hv'],rec['igd'],rec['spread'] = scores(norm,normalize(ref))
            rec['ref_size'] = len(ref)
            rec['hv_gap_to_ref'] = hv(normalize(ref))-rec['hv']
            rec['energy_best_f1'] = F[-1,0]
            rec['hv_all_bounds'] = hv((F-pool.min(axis=0))/np.ptp(pool,axis=0))
            rec['outside_hv'] = int((norm>1.1).any(axis=1).sum())
            rec['ref_hits'] = 0
            for f in F:
                hit = int((ref==f).all(axis=1).any())
                rec['ref_hits'] += hit
                points.append(dict(instance=ds,algorithm=rec['algorithm'],f1=f[0],f2=f[1],on_reference=hit))
            summary.append(rec)
            print(ds, rec['algorithm'], rec['hv'], rec['igd'], rec['spread'])
            opt = rec['algorithm']=='nsga_opt'
            ax.scatter(*F.T,color=color,s=46 if opt else 19,alpha=0.95 if opt else 0.75,
                       label=algos[rec['algorithm']][1],marker='*' if opt else 'o',zorder=4 if opt else 2)
            hist = []
            for g in [1,10,50]+list(range(100,10001,100)):
                value = hv(normalize(T[g-1,ok[g-1]]))
                hist.append((g,value))
                curve.append(dict(instance=ds,algorithm=rec['algorithm'],generation=g,feasible=ok[g-1].sum(),hv=value))
            assert abs(hist[-1][1]-rec['hv'])<1e-8
            line.plot(*zip(*hist),color=color,lw=2.4 if opt else 1.5,zorder=4 if opt else 2)
        ax.set_title('Instance '+ds,weight='bold')
        ax.set_yscale('log')
        ax.set_xlabel('Số cảm biến bật')
        line.set_xlabel('Thế hệ (thang log)')
        line.set_xscale('log')
        line.set_ylim(0,1.24)
        for a in (ax,line):
            a.grid(alpha=0.2)
            a.spines[['right','top']].set_visible(False)
    axes[0,0].set_ylabel('Năng lượng (thang log)')
    axes[1,0].set_ylabel('HV của quần thể hiện tại')
    fig.legend(*axes[0,0].get_legend_handles_labels(),loc='upper center',ncol=3,frameon=False)
    fig.tight_layout(rect=[0,0,1,.92])
    fig.savefig(out/filename,dpi=160)
save('runs.csv',summary)
save('fronts.csv',points)
save('convergence.csv',curve)
save('solutions.csv',audit)
