#!/usr/bin/env python3
"""Factorial control, held-out combinations and independent linear probes."""
import json
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from experiment import Network
from three_experiments import TASKS, make_data, fit, score, forward

ROOT=Path(__file__).resolve().parent
KINDS=('local','local_recurrent','feedforward','recurrent')
SEEDS=(11,22,33)
HELD={(0,0),(1,3),(2,0),(3,3)}
ALL={(i,j) for i in range(4) for j in range(4)}
LEVELS=np.array([-1.,-.35,.35,1.])


def novel_data(seed,n,held_out):
    rng=np.random.default_rng(seed)
    pairs=np.array(sorted(HELD if held_out else ALL-HELD))
    ids=pairs[rng.integers(0,len(pairs),n)]
    s,c=LEVELS[ids[:,0]],LEVELS[ids[:,1]]
    number=rng.integers(0,2,n)
    x=np.stack((np.stack((s,s*s),axis=1),np.stack((c,c*c),axis=1),np.eye(2)[number]),axis=1)
    target=np.logical_xor(s>0,c>0).astype(float)
    return np.repeat(x[:,None],3,axis=1),target,ids


def attributes(x): return {'shape':x[:,0,0,1].astype(int),'color':x[:,0,1,1].astype(int),'number':x[:,0,2,1].astype(int)}


def features(model,x):
    _,(p,w)=forward(model,x)
    out={f'processor_{i+1}':[v[:,i] for v in p] for i in range(3)}
    if w: out['workspace']=w
    return out


def probe(model):
    # Both probe splits are fresh random samples, disjoint from the task training/evaluation draws.
    px,_=make_data(401,1024,'delayed_recall'); qx,_=make_data(501,1024,'delayed_recall')
    train_f,test_f=features(model,px),features(model,qx)
    targets,labels=attributes(px),attributes(qx)
    output={}
    for module in train_f:
        output[module]={}
        for task in targets:
            output[module][task]=[]
            for t in range(3):
                classifier=LogisticRegression(C=1.,max_iter=1000,random_state=0)
                classifier.fit(train_f[module][t],targets[task])
                output[module][task].append(float(classifier.score(test_f[module][t],labels[task])))
    return output


def main():
    result={'design':{'models':list(KINDS),'seeds':list(SEEDS),'epochs':25,'batch_size':128,'learning_rate':.003,'optimizer':'Adam',
                      'held_out_pairs':sorted(map(list,HELD)),'seen_pairs':sorted(map(list,ALL-HELD)),
                      'novel_task':'XOR of shape and color sign; symbolic levels -1,-.35,.35,1',
                      'probe':'independent regularized linear logistic decoders for shape/color/number, each processor and workspace at each time, fit on fresh seed 401, score on fresh seed 501; applied to delayed recall models',
                      'note':'Independent random draws can repeat the same symbolic combinations; probes assess linear predictability, not all accessible information.'},
            'tasks':{},'novel_combinations':{}}
    for task in TASKS:
        x,y=make_data(101,2048,task); vx,vy=make_data(201,512,task); tx,ty=make_data(301,2048,task)
        result['tasks'][task]={}
        for seed in SEEDS:
            result['tasks'][task][str(seed)]={}
            for kind in KINDS:
                model=Network(kind,seed); fit(model,x,y,seed,25,128,.003)
                item={'parameters':model.count(),'validation_accuracy':score(model,vx,vy),'test_accuracy':score(model,tx,ty)}
                if task=='delayed_recall': item['probes']=probe(model)
                result['tasks'][task][str(seed)][kind]=item
    for seed in SEEDS:
        x,y,_=novel_data(601,3072,False); vx,vy,_=novel_data(701,1024,False); tx,ty,_=novel_data(801,2048,True)
        result['novel_combinations'][str(seed)]={}
        for kind in KINDS:
            model=Network(kind,seed); fit(model,x,y,seed,25,128,.003)
            result['novel_combinations'][str(seed)][kind]={'parameters':model.count(),'seen_validation_accuracy':score(model,vx,vy),'unseen_test_accuracy':score(model,tx,ty)}
    (ROOT/'improvements-results.json').write_text(json.dumps(result,indent=2)+'\n')
    summary={'parameters':{kind:Network(kind,11).count() for kind in KINDS},
             'task_test_acc':{t:{k:[result['tasks'][t][str(s)][k]['test_accuracy'] for s in SEEDS] for k in KINDS} for t in TASKS},
             'unseen_acc':{k:[result['novel_combinations'][str(s)][k]['unseen_test_accuracy'] for s in SEEDS] for k in KINDS}}
    print(json.dumps(summary,indent=2))

if __name__=='__main__': main()
