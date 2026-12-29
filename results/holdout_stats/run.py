"""Launch the holdout trial from the repository root."""
import json
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent / "result_300_seed2026"
ALGORITHMS = {
    "nsga": "nsga_exp.py",
    "moead": "moead_exp.py",
    "nspso": "nspso_exp.py",
    "weak_decoder": "common_decoder.py",
    "mixed_var_nsga": "mixed-var-nsga.py",
    "ps_moead_prob": "ps-moead-prob.py",
    "nsga_opt": "optimzed-nsga/optimized_nsga1.py",
}
INSTANCES = Path("dataset/batches/holdout.txt").read_text().split()
ENV = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")


def run(job):
    instance, algorithm = job
    command = [sys.executable, "-Bu", "algorithms/" + ALGORITHMS[algorithm], instance,
               "--max-gen", "300", "--run-start", "0", "--run-end", "10",
               "--seed", "2026", "--k", "2.0", "--beta", "1.0", "--gamma", "0.5",
               "--result-root", str(ROOT)]
    if algorithm == "nsga_opt":
        command += ["--tech", "init,ops,hv"]
    if algorithm in {"mixed_var_nsga", "ps_moead_prob"}:
        command += ["--radius", "int"]
    with (ROOT / f"{algorithm}_{instance}.log").open("x") as log:
        subprocess.run(command, check=True, env=ENV, stdout=log, stderr=subprocess.STDOUT)
    print(algorithm, instance, flush=True)


if __name__ == "__main__":
    ROOT.mkdir()
    import hashlib
    (ROOT / "inputs.json").write_text(json.dumps({
        str(p): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(Path("algorithms").rglob("*.py"))
    }, indent=2))
    # Start slower NSPSO jobs first.
    order = ["nspso", "nsga", "moead", "ps_moead_prob", "mixed_var_nsga", "nsga_opt", "weak_decoder"]
    jobs = [(instance, algorithm) for algorithm in order for instance in INSTANCES]
    with ThreadPoolExecutor(max_workers=12) as pool:
        list(pool.map(run, jobs))
