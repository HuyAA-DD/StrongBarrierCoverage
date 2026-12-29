import sys,os,time,json,subprocess
from pathlib import Path
root=Path(__file__).resolve().parent / 'result_03718d38_seed42'
if len(sys.argv)==1:
    root.mkdir(exist_ok=False)
    procs=[]
    for ds in ['300_0','100_0']:
        for a in ['nspso_exp','ps-moead-prob','moead_exp','nsga_exp','mixed-var-nsga','common_decoder']:
            tag=f'{a}_{ds}'
            with open(root/(tag+'.log'),'x') as log:
                procs.append(subprocess.Popen([sys.executable,'-Bu',__file__,a,ds],stdout=log,stderr=subprocess.STDOUT,env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')))
    status=[p.wait() for p in procs]
    print(status)
    sys.exit(any(status))
a,ds=sys.argv[1:]
sys.path.insert(0,'algorithms')
sys.argv=[a+'.py',ds,'--seed','42','--max-gen','10000','--run-end','1','--k','2.0','--gamma','0.5','--beta','1.0','--result-root',str(root)]
stats=dict(command=sys.argv,initial=0,valid=0,calls=0)
start=time.perf_counter()
if '-' in a:
    import runpy
    runpy.run_path('algorithms/'+a+'.py',run_name='__main__')
else:
    mod=__import__(a)
    fn=mod.evaluate
    def track(gene):
        out=fn(gene)
        ok=out[0]!=mod.infeasible_f1 if a=='common_decoder' else out[2]==0
        stats['initial']+=int(stats['calls']<32 and ok)
        stats['valid']+=int(ok)
        stats['calls']+=1
        return out
    mod.evaluate=track
    mod.main()
stats.update(wall=time.perf_counter()-start,cpu=time.process_time())
(root/f'{a}_{ds}.json').write_text(json.dumps(stats))
