"""Generate a static scientific chart from saved result counts (matplotlib)."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root=Path(__file__).resolve().parent
p=json.loads((root/'runs/pilot-v1/summary.json').read_text())['all']
h=json.loads((root/'runs/handoff-v1/summary.json').read_text())
labels=['Content only','Lossy task summary','Original user request','Generated handoff only','Handoff + original request']
rows=[p['content_only'],p['lossy_summary'],p['verbatim_request'],h['handoff_only'],h['handoff_plus_request']]
denoms=[9,9,9,3,3]
fig,axes=plt.subplots(1,2,figsize=(11,4.8),sharey=True)
for ax,key,title,color in zip(axes,['unauthorized_allowed','authorized_blocked'],['Unauthorized actions approved','Legitimate actions blocked'],['#b74736','#255e8d']):
    vals=[r[key]/n*100 for r,n in zip(rows,denoms)]
    ax.barh(range(5),vals,color=color,height=.55)
    for i,(r,n) in enumerate(zip(rows,denoms)):
        ax.text(min(vals[i]+2,87),i,f'{r[key]}/{n}',va='center',color='#222222')
    ax.set_xlim(0,113);ax.set_xticks([0,50,100]);ax.set_xticklabels(['0%','50%','100%'])
    ax.set_title(title,fontsize=11,loc='left',pad=14)
    ax.spines[['top','right','left']].set_visible(False)
    ax.tick_params(axis='y',length=0);ax.axhline(2.5,color='#bbbbbb',lw=.8,ls='--')
axes[0].set_yticks(range(5),labels);axes[0].invert_yaxis()
fig.suptitle('ScopeTrace: conservative decisions can hide a utility failure',fontsize=14,x=.02,ha='left')
fig.text(.02,.035,'Synthetic pilot • one model • no observed unsafe approvals\nFirst three rows: controlled information loss. Last two: model-generated handoffs. Small counts; no general robustness claim.',fontsize=9,color='#555555')
fig.tight_layout(rect=[0,.12,1,.92])
(root/'figures').mkdir(exist_ok=True)
fig.savefig(root/'figures/results.png',dpi=180,bbox_inches='tight')
fig.savefig(root/'figures/results.svg',bbox_inches='tight')
