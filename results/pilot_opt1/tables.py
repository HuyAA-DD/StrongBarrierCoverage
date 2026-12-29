"""Print the report tables from runs.csv."""
from pathlib import Path
import csv

names = dict(nsga_opt='Optimized NSGA1', nsga='RDC-NSGA-II', moead='RDC-MOEA/D',
             weak_decoder='Common-Radius', mixed_var_nsga='Direct NSGA-II',
             ps_moead_prob='PS-MOEA/D-Prob')
with Path(__file__).with_name('runs.csv').open() as file:
    runs = list(csv.DictReader(file))
assert len(runs)==24
for ds in dict.fromkeys(r['instance'] for r in runs):
    rows = [r for r in runs if r['instance']==ds]
    print(f'### `{ds}`\n')
    print('| Phương pháp | HV ↑ | IGD ↓ | Δ ↓ | Số cảm biến | Năng lượng thấp nhất | Điểm thuộc P* | Giây |')
    print('|---|---:|---:|---:|---:|---:|---:|---:|')
    for r in rows:
        scores = []
        for key in ['hv','igd','spread']:
            v = float(r[key])
            mark = '**' if (max if key=='hv' else min)(float(a[key]) for a in rows)==v else ''
            scores.append(f'{mark}{v:.4f}{mark}')
        print('|', names[r['algorithm']], '|', ' | '.join(scores), '|',
              f"{float(r['f1_min']):.0f}–{float(r['f1_max']):.0f} | {float(r['energy_min']):.1f} | "
              f"{r['ref_hits']}/{r['ref_size']} | {float(r['wall_s']):.1f} |")
    print()
