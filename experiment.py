"""LCubS benchmark. Python 3.9+; install psutil. Run from project directory."""
import argparse
import csv
import json
import random
import statistics
import string
import subprocess
import sys
import time
from pathlib import Path

import psutil
import baseline
import fasterAlgo as fast

ALGORITHMS = {
    'Baseline': baseline.longest_cubic_subsequence,
    'Standard DP': fast.longest_cubic_subsequence,
    'Counter Pruned DP': fast.longest_cubic_subsequence_pruned,
    'Prefix Sum Pruned DP': fast.longest_cubic_subsequence_prefix,
    'Sorted Pruned DP': fast.longest_cubic_subsequence_sorted,
}
FIELDS = ['experiment','structure','n','alphabet_size','observed_sigma','case_id',
          'input','algorithm','status','runtime_s','peak_rss_mib','output_length',
          'total_splits','pruned_splits','dp_calls','dp_cells','pruning_rate_pct','detail']


def worker(name, s, instrument):
    # Count actual interior DP states, without modifying the algorithms.
    calls = cells = 0
    original = fast.lcs_three
    def counted(a, b, c):
        nonlocal calls, cells
        calls += 1
        cells += len(a)*len(b)*len(c)
        return original(a,b,c)
    if instrument:
        fast.lcs_three = counted
    try:
        start = time.perf_counter()
        raw = ALGORITHMS[name](s)
        elapsed = time.perf_counter() - start
    finally:
        fast.lcs_three = original
    result, stats = raw if isinstance(raw, tuple) else (raw, {})
    k = len(result)//3
    if len(result)%3 or result != result[:k]*3 or not baseline.is_subsequence(result,s):
        raise ValueError('Invalid cubic subsequence')
    out = {'runtime_s':elapsed, 'output_length':len(result)}
    if instrument and name != 'Baseline':
        total = (len(s)-1)*(len(s)-2)//2 if len(s)>=3 else 0
        if stats and (stats['dp_calls'] != calls or stats['total_splits'] != total or stats['pruned_splits'] != total-calls):
            raise ValueError('Inconsistent pruning statistics')
        out.update(total_splits=total, pruned_splits=total-calls, dp_calls=calls,
                   dp_cells=cells, pruning_rate_pct=100*(total-calls)/total if total else None)
    print(json.dumps(out), flush=True)


def run_once(name, s, instrument, timeout, memory_mib):
    # Fresh process per run; hard wall-clock watchdog, sampled RSS watchdog.
    p = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), '--worker',
                          name, s, '1' if instrument else '0'],
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    proc = psutil.Process(p.pid)
    start = time.monotonic()
    peak = 0
    status = 'ok'
    while True:
        try:
            peak = max(peak, proc.memory_info().rss)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
        if peak > memory_mib * 1024**2:
            status = 'memory_limit'
            break
        if p.poll() is not None:
            break
        if time.monotonic()-start >= timeout:
            status = 'timeout'
            break
        time.sleep(0.005)
    if status != 'ok':
        if p.poll() is None:
            p.kill()
        p.communicate()
        return {'status':status, 'peak_rss_mib':peak/1024**2}
    stdout, stderr = p.communicate()
    if p.returncode:
        return {'status':'error','detail':stderr.strip()[-500:]}
    try:
        result = json.loads(stdout)
    except ValueError:
        return {'status':'error','detail':'Invalid worker output'}
    result['status'] = 'ok'
    if instrument:
        result['peak_rss_mib'] = peak/1024**2
    return result


def benchmark(name, s, args):
    times, lengths = [], []
    for _ in range(args.repeats):
        r = run_once(name,s,False,args.timeout,args.memory)
        if r['status'] != 'ok':
            return {'status':r['status'], 'peak_rss_mib':r.get('peak_rss_mib'), 'detail':r.get('detail','timing run failed')}
        times.append(r['runtime_s'])
        lengths.append(r['output_length'])
    r = run_once(name,s,True,args.timeout,args.memory)
    if r['status'] != 'ok':
        return {'status':r['status'], 'peak_rss_mib':r.get('peak_rss_mib'),
                'detail':r.get('detail','memory/instrumentation run failed')}
    if any(x != r['output_length'] for x in lengths):
        raise ValueError('Inconsistent output length across repeats')
    r['runtime_s'] = statistics.median(times)
    return r


def make_input(rng,n,alphabet,structure):
    if structure == 'uniform':
        return ''.join(rng.choices(alphabet,k=n))
    if structure == 'repetitive':
        return rng.choice(alphabet)*n
    if structure == 'periodic':
        block = ''.join(rng.choices(alphabet,k=max(1,n//3)))
        return (block*((n+len(block)-1)//len(block)))[:n]
    if structure == 'distinct':
        chars = list(string.ascii_letters + string.digits)
        if n > len(chars):
            chars = [chr(0x400+i) for i in range(n)]
        return ''.join(rng.sample(chars,n))
    raise ValueError(structure)


def run_suite(args):
    rng = random.Random(args.seed)
    order_rng = random.Random(args.seed+1)
    folder = Path(args.output)
    folder.mkdir(parents=True,exist_ok=True)
    all_rows = []
    active = set(ALGORITHMS)
    sizes = [6,9] if args.quick else [6,9,12,15,18,21,24,30,40,50,75,100,150,200,300,500]
    alphabet_n = 9 if args.quick else args.alphabet_n
    cases = min(2,args.cases) if args.quick else args.cases
    with (folder/'results.csv').open('w',newline='',encoding='utf-8') as f:
        writer = csv.DictWriter(f,fieldnames=FIELDS)
        writer.writeheader()
        def group(experiment,n,alphabet,structure,names):
            failed = set()
            for case in range(cases):
                s = make_input(rng,n,alphabet,structure)
                names_ordered = [a for a in ALGORITHMS if a in names]
                order_rng.shuffle(names_ordered)
                observed = set()
                for name in names_ordered:
                    row = dict(experiment=experiment, structure=structure,n=n,
                               alphabet_size=n if structure=='distinct' else len(alphabet),
                               observed_sigma=len(set(s)),case_id=case,input=s,algorithm=name)
                    row.update(benchmark(name,s,args))
                    writer.writerow(row)
                    f.flush()
                    all_rows.append(row)
                    print(f'{experiment} n={n} case={case} {name}: {row["status"]}',flush=True)
                    if row['status']=='ok':
                        observed.add(row['output_length'])
                    else:
                        failed.add(name)
                if len(observed)>1:
                    raise ValueError(f'Algorithms disagree for {s!r}; see results.csv')
            return failed
        for n in sizes:
            if not active:
                break
            active -= group('scalability',n,'atcg','uniform',active)
        for sigma in ([2,4] if args.quick else [2,4,8,16,26]):
            group('alphabet',alphabet_n,string.ascii_lowercase[:sigma],'uniform',set(ALGORITHMS))
        for structure in ['uniform','repetitive','periodic','distinct']:
            group('structure',alphabet_n,'atcg',structure,set(ALGORITHMS))
    with (folder/'summary.csv').open('w',newline='',encoding='utf-8') as f:
        fields=['experiment','structure','n','alphabet_size','algorithm','successful_cases','total_cases',
                'mean_runtime_s','max_peak_rss_mib','mean_dp_calls','mean_dp_cells','mean_pruning_rate_pct']
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader()
        keys=sorted({tuple(r[k] for k in fields[:5]) for r in all_rows})
        for key in keys:
            rows=[r for r in all_rows if tuple(r[k] for k in fields[:5])==key]
            ok=[r for r in rows if r['status']=='ok']
            def agg(k,fn):
                vals=[r[k] for r in ok if r.get(k) is not None]
                return fn(vals) if vals else None
            w.writerow(dict(zip(fields[:5],key),successful_cases=len(ok),total_cases=len(rows),
                mean_runtime_s=agg('runtime_s',statistics.mean),max_peak_rss_mib=agg('peak_rss_mib',max),
                mean_dp_calls=agg('dp_calls',statistics.mean),mean_dp_cells=agg('dp_cells',statistics.mean),
                mean_pruning_rate_pct=agg('pruning_rate_pct',statistics.mean)))
    with (folder/'scalability.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f); w.writerow(['algorithm','largest_passed_tested_n','first_failed_tested_n','reached_test_ceiling','mean_runtime_s','max_peak_rss_mib'])
        for name in ALGORITHMS:
            groups={n:[r for r in all_rows if r['experiment']=='scalability' and r['algorithm']==name and r['n']==n] for n in sizes}
            passed=[n for n,rs in groups.items() if len(rs)==cases and all(r['status']=='ok' for r in rs)]
            failed=[n for n,rs in groups.items() if any(r['status']!='ok' for r in rs)]
            top=max(passed) if passed else None
            rs=groups[top] if top is not None else []
            w.writerow([name,top,min(failed) if failed else None,top==sizes[-1],statistics.mean(r['runtime_s'] for r in rs) if rs else None,max(r['peak_rss_mib'] for r in rs) if rs else None])
    import platform
    (folder/'settings.json').write_text(json.dumps(dict(vars(args),python=sys.version,platform=platform.platform(),processor=platform.processor(),logical_cpus=psutil.cpu_count(),ram_mib=psutil.virtual_memory().total/1024**2,sizes=sizes,actual_cases=cases),indent=2),encoding='utf-8')


if __name__ == '__main__':
    if len(sys.argv)>1 and sys.argv[1]=='--worker':
        worker(sys.argv[2],sys.argv[3],sys.argv[4]=='1')
    else:
        p=argparse.ArgumentParser(description=__doc__)
        p.add_argument('--quick',action='store_true',help='Small smoke test, not final report data')
        p.add_argument('--output',default='experiment_results')
        p.add_argument('--seed',type=int,default=42)
        p.add_argument('--cases',type=int,default=5)
        p.add_argument('--repeats',type=int,default=3)
        p.add_argument('--timeout',type=float,default=10)
        p.add_argument('--memory',type=float,default=512,help='RSS limit in MiB')
        p.add_argument('--alphabet-n',type=int,default=50)
        args=p.parse_args()
        if min(args.cases,args.repeats,args.timeout,args.memory,args.alphabet_n)<=0:
            p.error('Parameters must be positive')
        run_suite(args)
