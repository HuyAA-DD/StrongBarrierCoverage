"""Run the three GMM comparisons after creating the fix1 pilot directory."""
import os
from pathlib import Path
import subprocess
import sys

runner = Path(__file__).with_name('run_fix1.py')
root = runner.parent / 'result_03718d38_seed42'
env = dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1')
jobs = []
for ds in ('gmm_300_0', 'gmm_100_0'):
    for algo in ('nsga_exp', 'mixed-var-nsga', 'common_decoder'):
        with (root/f'{algo}_{ds}.log').open('x') as log:
            jobs.append(subprocess.Popen([sys.executable, '-Bu', str(runner), algo, ds],
                                         stdout=log, stderr=subprocess.STDOUT, env=env))
status = [job.wait() for job in jobs]
print(status)
sys.exit(any(status))
