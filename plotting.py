"""Generate report figures from experiment_results CSV files.
Usage: python plotting.py --input experiment_results --output figures
Dependencies: pandas, matplotlib
"""
import argparse
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

NAMES = ['Baseline','Standard DP','Counter Pruned DP','Prefix Sum Pruned DP','Sorted Pruned DP']
SHORT = ['Baseline','Standard DP','Counter DP','Prefix DP','Sorted DP']
MARKERS = ['o','s','^','D','v']
STYLES = ['-','-','--',':','-.']

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, default=Path('experiment_results'))
    parser.add_argument('--output', type=Path, default=Path('figures'))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    raw = pd.read_csv(args.input/'results.csv')
    summary = pd.read_csv(args.input/'summary.csv')
    limits = pd.read_csv(args.input/'scalability.csv').set_index('algorithm')
    keys = ['experiment','structure','n','alphabet_size','algorithm']
    counts = raw.groupby(keys).status.agg(total_cases='size', successful_cases=lambda x: (x=='ok').sum())
    check = summary.set_index(keys).join(counts, rsuffix='_raw')
    for key in ['total_cases','successful_cases']:
        assert (check[key] == check[key+'_raw']).all(), f'Mismatch: {key}'
    valid = summary[summary.successful_cases.eq(summary.total_cases) & summary.total_cases.gt(0)]
    scale = valid[valid.experiment.eq('scalability')]
    alphabet = valid[valid.experiment.eq('alphabet')]
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.labelsize':11,'axes.titlesize':12,'legend.fontsize':8.5,'figure.dpi':150})
    def save(fig,name):
        fig.tight_layout(pad=1.2)
        fig.savefig(args.output/name,dpi=300,bbox_inches='tight',facecolor='white')
        plt.close(fig)
    def lines(ax,data,x,y,names=NAMES):
        for idx,name in enumerate(NAMES):
            if name not in names: continue
            d=data[data.algorithm.eq(name)].sort_values(x)
            if not d.empty:
                ax.plot(d[x],d[y],marker=MARKERS[idx],linestyle=STYLES[idx],label=SHORT[idx],linewidth=1.6,markersize=4.5)
        ax.grid(True,alpha=.22)
    fig,ax=plt.subplots(figsize=(6.6,3.7))
    lines(ax,scale,'n','mean_runtime_s')
    ax.set_yscale('log'); ax.set_xlabel('Input length (n)'); ax.set_ylabel('Mean runtime (s)')
    ax.set_title('Runtime vs. input length (alphabet size = 4)')
    ax.legend(loc='lower right',ncol=2,frameon=True)
    ax.text(.02,.97,'Only groups with 5/5 successful cases shown',transform=ax.transAxes,va='top',fontsize=8)
    save(fig,'01_runtime.png')
    fig,ax=plt.subplots(figsize=(6.6,3.2))
    d=limits.loc[NAMES]; y=range(len(NAMES))
    ax.barh(y,d.largest_passed_tested_n,height=.5,label='Largest passed')
    ax.scatter(d.first_failed_tested_n,y,marker='x',s=55,label='First failed')
    ax.set_yticks(list(y),SHORT); ax.invert_yaxis(); ax.set_xlim(0,165)
    for i,v in enumerate(d.largest_passed_tested_n): ax.text(v+2,i,str(v),va='center',fontsize=9)
    ax.set_xlabel('Tested input length (n)'); ax.set_title('Scalability under the 10-second limit')
    ax.legend(loc='upper right'); ax.grid(axis='x',alpha=.2)
    save(fig,'02_scalability.png')
    d=scale[scale.n.eq(100)].set_index('algorithm').loc[NAMES[1:]]
    fig,ax=plt.subplots(figsize=(6.2,3.4))
    bars=ax.bar(SHORT[1:],d.mean_dp_cells/1e6)
    ax.bar_label(bars,fmt='%.1f',padding=3,fontsize=9); ax.set_ylim(0,max(d.mean_dp_cells/1e6)*1.17)
    ax.set_ylabel('Mean DP states (millions)'); ax.set_title('Dynamic programming work (n = 100)'); ax.grid(axis='y',alpha=.2)
    save(fig,'03_dp_states.png')
    fig,ax=plt.subplots(figsize=(6.2,3.4))
    lines(ax,scale,'n','mean_pruning_rate_pct',NAMES[2:])
    ax.set_ylim(0,105); ax.yaxis.set_major_formatter(PercentFormatter(100)); ax.set_xlabel('Input length (n)'); ax.set_ylabel('Mean pruning rate')
    ax.set_title('Fraction of splits skipped'); ax.legend(loc='lower left')
    save(fig,'04_pruning.png')
    fig,ax=plt.subplots(figsize=(6.2,3.5))
    lines(ax,alphabet,'alphabet_size','mean_runtime_s',NAMES[1:]); ax.set_yscale('log')
    ax.set_xticks(sorted(alphabet.alphabet_size.unique())); ax.set_xlabel('Alphabet size'); ax.set_ylabel('Mean runtime (s)')
    ax.set_title('Runtime vs. alphabet size (n = 50)'); ax.legend(loc='lower right',ncol=2)
    ax.text(.02,.03,'Baseline: all cases timed out',transform=ax.transAxes,fontsize=8)
    save(fig,'05_alphabet.png')
    fig,ax=plt.subplots(figsize=(6.2,3.5))
    lines(ax,alphabet,'alphabet_size','mean_pruning_rate_pct',NAMES[2:]); ax.set_ylim(0,105)
    ax.set_xticks(sorted(alphabet.alphabet_size.unique())); ax.yaxis.set_major_formatter(PercentFormatter(100)); ax.set_xlabel('Alphabet size'); ax.set_ylabel('Mean pruning rate')
    ax.set_title('Alphabet size and pruning effectiveness (n = 50)'); ax.legend(loc='lower left')
    save(fig,'06_alphabet_pruning.png')
    print(f'Generated six figures in {args.output}; {len(raw)} raw records, {raw.status.value_counts().to_dict()}')

if __name__ == '__main__':
    main()
