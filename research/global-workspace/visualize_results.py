#!/usr/bin/env python3
"""Reconstruct model C and plot measured activations, recall and interventions."""
import json
import os
import sys
from pathlib import Path
import numpy as np
# Optional extra library path; NumPy has already been imported from the research environment.
if os.environ.get('RAVIA_PLOT_DEPS'):
    sys.path.append(os.environ['RAVIA_PLOT_DEPS'])
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from experiment import Network
from three_experiments import make_data, fit, forward
from interventions import weights_hash

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'figures'
OUT.mkdir(exist_ok=True)
SEEDS = (11,22,33)
plt.rcParams.update({'font.size':11, 'axes.spines.top':False, 'axes.spines.right':False,
                     'figure.facecolor':'white', 'axes.titlesize':14, 'savefig.bbox':'tight'})

def save(fig,name):
    for suffix in ('png','svg'): fig.savefig(OUT / f'{name}.{suffix}',dpi=180)
    plt.close(fig)


def main():
    interventions = json.loads((ROOT/'intervention-results.json').read_text())
    x,y = make_data(101,2048,'delayed_recall')
    tx,ty = make_data(301,2048,'delayed_recall')
    matrices = {}
    curves = {'intact':{},'recurrence_disabled':{}}
    for seed in SEEDS:
        model=Network('recurrent',seed)
        fit(model,x,y,seed,25,128,.003)
        expected=interventions['results']['delayed_recall'][str(seed)]['weights_sha256']
        if weights_hash(model) != expected:
            raise RuntimeError(f'Reconstructed seed {seed} differs from recorded weights; use matching NumPy and training settings')
        _,(_,states)=forward(model,tx)
        matrices[str(seed)]=np.stack([s[ty==1].mean(axis=0)-s[ty==0].mean(axis=0) for s in states])
        for condition in curves:
            saved=model.p['recurrent'].copy()
            if condition=='recurrence_disabled': model.p['recurrent'].fill(0)
            try:
                curves[condition][str(seed)] = [float(np.mean((forward(model,tx[:,:t+1])[0]>=0)==ty)) for t in range(3)]
            finally: model.p['recurrent'][...] = saved
        baseline=curves['intact'][str(seed)][-1]
        ablated=curves['recurrence_disabled'][str(seed)][-1]
        recorded=interventions['results']['delayed_recall'][str(seed)]
        assert baseline == recorded['intact_accuracy']
        assert ablated == recorded['interventions']['disable_recurrence']['accuracy']

    # Each seed's hidden units have arbitrary order and signs: never average units across seeds.
    matrix=matrices['11']
    fig,ax=plt.subplots(figsize=(8.1,4.8),layout='constrained')
    v=float(np.max(np.abs(matrix)))
    im=ax.imshow(matrix.T,cmap='RdBu_r',vmin=-v,vmax=v,aspect='auto')
    ax.set_xticks(range(3),['Stimulus','Blank 1','Blank 2'])
    ax.set_yticks(range(7),[str(i) for i in range(1,8)])
    ax.set_xlabel('Sequence step'); ax.set_ylabel('Workspace unit')
    ax.set_title('Shape-related activation difference\nModel C · delayed recall · seed 11')
    c=fig.colorbar(im,ax=ax,pad=.03); c.set_label('Mean activation: square minus circle')
    fig.text(.5,-.02,'Exploratory test set · unit signs and ordering are arbitrary',ha='center',fontsize=9,color='#555')
    save(fig,'activation-heatmap')

    fig,ax=plt.subplots(figsize=(8.1,4.8),layout='constrained')
    for condition,label,color in [('intact','Intact recurrence','#168b79'),('recurrence_disabled','Recurrence disabled','#557bb9')]:
        vals=np.array([curves[condition][str(s)] for s in SEEDS])*100
        for row in vals: ax.plot(range(3),row,color=color,alpha=.25,lw=1.3)
        ax.plot(range(3),vals.mean(axis=0),color=color,marker='o',lw=2.8,label=label)
    ax.axhline(50,color='#888',lw=1,ls='--',label='50% reference')
    ax.set_xticks(range(3),['Stimulus','Blank 1','Blank 2'])
    ax.set_ylim(0,105); ax.set_ylabel('Shape classification accuracy (%)'); ax.set_xlabel('Sequence step')
    ax.set_title('Recall readout across time\nModel C · same head at each step')
    ax.legend(loc='lower left',frameon=False)
    fig.text(.5,-.02,'Means and individual runs, 3 seeds; head trained at final step only',ha='center',fontsize=9,color='#555')
    save(fig,'persistence-curve')

    labels=['Shape','Shape + color','Delayed recall']; tasks=['shape','integration','delayed_recall']
    conditions=[('intact','Intact','#274d73'),('disable_broadcast','Broadcast off','#bf7356'),('disable_recurrence','Recurrence off','#168b79')]
    fig,ax=plt.subplots(figsize=(9.1,5),layout='constrained')
    for j,(condition,label,color) in enumerate(conditions):
        means=[]; allvals=[]
        for task in tasks:
            vals=[]
            for seed in SEEDS:
                r=interventions['results'][task][str(seed)]
                vals.append(100*(r['intact_accuracy'] if condition=='intact' else r['interventions'][condition]['accuracy']))
            means.append(np.mean(vals)); allvals.append(vals)
        positions=np.arange(3)+(j-1)*.25
        ax.bar(positions,means,width=.22,color=color,label=label)
        for p,vals in zip(positions,allvals): ax.scatter([p-.035,p,p+.035],vals,color='#222',s=12,zorder=4)
    ax.axhline(50,color='#888',lw=1,ls='--'); ax.set_ylim(0,110)
    ax.set_xticks(range(3),labels); ax.set_ylabel('Held-out accuracy (%)')
    ax.set_title('Post-training interventions on Model C')
    ax.legend(frameon=False,ncol=3,loc='upper center')
    fig.text(.5,-.02,'Bars: seed means; dots: individual seeds · broadcast off disconnects the output',ha='center',fontsize=9,color='#555')
    save(fig,'ablation-results')
    output={'scope':'exploratory reused test set; states reconstructed from matching recorded weights',
            'model':'recurrent workspace, delayed recall','seed_hash_checked':list(SEEDS),
            'activation_difference_square_minus_circle':{k:v.tolist() for k,v in matrices.items()},
            'accuracy_over_time':curves,'intervention_source':'../intervention-results.json'}
    (OUT/'figure-data.json').write_text(json.dumps(output,indent=2)+'\n')
    print(json.dumps({'output':str(OUT),'accuracy_over_time':curves},indent=2))

if __name__=='__main__': main()
