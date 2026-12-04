#!/usr/bin/env python3
"""Pipeline técnico avançado para a classificação NAF/PAF sem leakage."""
from __future__ import annotations
import argparse, json, os, platform, sys, time, tracemalloc
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
import numpy as np
import sklearn
from sklearn.base import clone
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (average_precision_score, balanced_accuracy_score,
    f1_score, matthews_corrcoef, precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from src.read_data import read_data

SEEDS=[101,202,303,404,505]

def metric_dict(y, pred, score):
    return {
        'balanced_accuracy': float(balanced_accuracy_score(y,pred)),
        'precision': float(precision_score(y,pred,zero_division=0)),
        'recall': float(recall_score(y,pred,zero_division=0)),
        'f1': float(f1_score(y,pred,zero_division=0)),
        'mcc': float(matthews_corrcoef(y,pred)),
        'roc_auc': float(roc_auc_score(y,score)),
        'average_precision': float(average_precision_score(y,score)),
    }

def score_of(model, X):
    if hasattr(model,'predict_proba'): return model.predict_proba(X)[:,1]
    return model.decision_function(X)

def optional_models(seed):
    models={
      'logistic_tuned': (Pipeline([('scaler',StandardScaler()),('model',LogisticRegression(max_iter=2500,class_weight='balanced',random_state=seed))]), {'model__C':[0.1,1,10]}),
      'random_forest_tuned': (RandomForestClassifier(n_estimators=250,class_weight='balanced',n_jobs=-1,random_state=seed), {'max_depth':[None,8,16], 'min_samples_leaf':[1,3]}),
      'hist_gradient_boosting_tuned': (HistGradientBoostingClassifier(random_state=seed), {'learning_rate':[0.03,0.1], 'max_leaf_nodes':[15,31], 'l2_regularization':[0.0,1.0]}),
      'svc_tuned': (Pipeline([('scaler',StandardScaler()),('model',SVC(class_weight='balanced',probability=True,random_state=seed))]), {'model__C':[0.5,2,8], 'model__gamma':['scale',0.03]}),
    }
    try:
        from catboost import CatBoostClassifier
        models['catboost_tuned']=(CatBoostClassifier(verbose=False,iterations=250,random_seed=seed,thread_count=2,auto_class_weights='Balanced'), {'depth':[4,6], 'learning_rate':[0.03,0.1]})
    except Exception: pass
    try:
        from lightgbm import LGBMClassifier
        models['lightgbm_tuned']=(LGBMClassifier(n_estimators=250,verbosity=-1,random_state=seed,class_weight='balanced'), {'num_leaves':[15,31], 'learning_rate':[0.03,0.1]})
    except Exception: pass
    return models

def try_tabpfn(Xtr,ytr,Xte,seed):
    try:
        from tabpfn import TabPFNClassifier
        model=TabPFNClassifier(device='cpu', n_estimators=4, random_state=seed)
        t=time.perf_counter(); model.fit(Xtr,ytr); pred=model.predict(Xte); score=score_of(model,Xte)
        return {'status':'completed','metrics':metric_dict(yte_global,pred,score),'elapsed_seconds':time.perf_counter()-t}
    except Exception as exc:
        return {'status':'skipped','reason':f'{type(exc).__name__}: {exc}'}

def json_safe(x):
    if isinstance(x,(np.integer,)): return int(x)
    if isinstance(x,(np.floating,)): return float(x) if np.isfinite(x) else None
    if isinstance(x,dict): return {str(k):json_safe(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)): return [json_safe(v) for v in x]
    return x

def run(data_path, out_path, seeds):
    global yte_global
    first=read_data(data_path,test_size=.2,random_state=seeds[0])
    reps=[]; all_rows=[]; importance_rows=[]; sensitivity_rows=[]; availability={}
    for seed in seeds:
        ds=read_data(data_path,test_size=.2,random_state=seed)
        Xtr,ytr=np.asarray(ds['X_train'],float),np.asarray(ds['y_train'],int)
        Xte,yte_global=np.asarray(ds['X_test'],float),np.asarray(ds['y_test'],int)
        inner=StratifiedKFold(n_splits=3,shuffle=True,random_state=seed)
        rep={'seed':seed,'models':{},'protocol':{'outer_holdout':.2,'inner_cv':3,'tuning':'GridSearchCV restricted to training partition'}}
        for name,(estimator,grid) in optional_models(seed).items():
            started=time.perf_counter(); tracemalloc.start()
            search=GridSearchCV(estimator,grid,scoring='average_precision',cv=inner,n_jobs=-1,refit=True,error_score='raise')
            try:
                search.fit(Xtr,ytr); model=search.best_estimator_; pred=model.predict(Xte); score=score_of(model,Xte)
                metrics=metric_dict(yte_global,pred,score)
                perm=permutation_importance(model,Xte,yte_global,scoring='average_precision',n_repeats=10,random_state=seed,n_jobs=-1)
                for f,mean,std in zip(ds['feature_names'],perm.importances_mean,perm.importances_std): importance_rows.append({'seed':seed,'model':name,'feature':f,'importance_mean':float(mean),'importance_std':float(std)})
                base=metrics['average_precision']
                for j,f in enumerate(ds['feature_names']):
                    Xpert=Xte.copy(); Xpert[:,j]=np.median(Xtr[:,j]); p=model.predict(Xpert); s=score_of(model,Xpert)
                    sensitivity_rows.append({'seed':seed,'model':name,'feature':f,'delta_average_precision':float(base-metric_dict(yte_global,p,s)['average_precision']),'delta_f1':float(metrics['f1']-metric_dict(yte_global,p,s)['f1'])})
                current={'status':'completed','best_params':search.best_params_,'metrics':metrics,'elapsed_seconds':time.perf_counter()-started,'peak_memory_mb':tracemalloc.get_traced_memory()[1]/(1024**2)}
                availability[name]='completed'
                all_rows.append({'seed':seed,'model':name,**metrics,'elapsed_seconds':current['elapsed_seconds'],'peak_memory_mb':current['peak_memory_mb']})
            except Exception as exc:
                current={'status':'failed','reason':f'{type(exc).__name__}: {exc}','elapsed_seconds':time.perf_counter()-started}; availability[name]='failed'
            finally: tracemalloc.stop()
            rep['models'][name]=json_safe(current)
        # Foundation model: never trigger interactive login in the unattended schedule.
        started=time.perf_counter(); tracemalloc.start()
        tab_result={'status':'pending_authorization','reason':'TabPFN requires one-time Prior Labs license acceptance; set ENABLE_TABPFN=1 only after authorization.'}
        try:
            from tabpfn import TabPFNClassifier
            if os.environ.get('ENABLE_TABPFN') != '1':
                raise RuntimeError('interactive TabPFN authorization disabled for unattended execution')
            model=TabPFNClassifier(device='cpu', n_estimators=4, random_state=seed,
                                   fit_mode='low_memory', ignore_pretraining_limits=True,
                                   show_progress_bar=False)
            model.fit(Xtr,ytr); pred=model.predict(Xte); score=score_of(model,Xte)
            metrics=metric_dict(yte_global,pred,score)
            perm=permutation_importance(model,Xte,yte_global,scoring='average_precision',n_repeats=5,random_state=seed,n_jobs=-1)
            for f,mean,std in zip(ds['feature_names'],perm.importances_mean,perm.importances_std):
                importance_rows.append({'seed':seed,'model':'tabpfn','feature':f,'importance_mean':float(mean),'importance_std':float(std)})
            base=metrics['average_precision']
            for j,f in enumerate(ds['feature_names']):
                Xpert=Xte.copy(); Xpert[:,j]=np.median(Xtr[:,j]); p=model.predict(Xpert); s=score_of(model,Xpert)
                ablated=metric_dict(yte_global,p,s)
                sensitivity_rows.append({'seed':seed,'model':'tabpfn','feature':f,'delta_average_precision':float(base-ablated['average_precision']),'delta_f1':float(metrics['f1']-ablated['f1'])})
            tab_result={'status':'completed','metrics':metrics,'elapsed_seconds':time.perf_counter()-started,'peak_memory_mb':tracemalloc.get_traced_memory()[1]/(1024**2)}
            all_rows.append({'seed':seed,'model':'tabpfn',**metrics,'elapsed_seconds':tab_result['elapsed_seconds'],'peak_memory_mb':tab_result['peak_memory_mb']})
            availability['tabpfn']='completed'
        except Exception as exc:
            if os.environ.get('ENABLE_TABPFN') == '1':
                tab_result={'status':'failed','reason':f'{type(exc).__name__}: {exc}','elapsed_seconds':time.perf_counter()-started}
                availability['tabpfn']='failed'
            else:
                availability['tabpfn']='pending_authorization'
        finally:
            tracemalloc.stop()
        rep['models']['tabpfn']=json_safe(tab_result)
        reps.append(rep)
    import pandas as pd
    rowdf=pd.DataFrame(all_rows); impdf=pd.DataFrame(importance_rows); sensdf=pd.DataFrame(sensitivity_rows)
    result={'metadata':{'generated_at_utc':datetime.now(timezone.utc).isoformat(),'script':'run_advanced.py','dataset_name':first['name'],'data_path':str(data_path),'target':first['target_names'][0],'features':list(first['feature_names']),'class_distribution':first['class_distribution'],'seeds':seeds,'nested_tuning':'3-fold GridSearchCV inside each training partition; holdout untouched until final evaluation','metrics':['balanced_accuracy','precision','recall','f1','mcc','roc_auc','average_precision'],'optional_components':availability,'python':sys.version,'platform':platform.platform(),'numpy':np.__version__,'scikit_learn':sklearn.__version__},'repetitions':reps,'rows':json_safe(rowdf.to_dict(orient='records')),'permutation_importance':json_safe(impdf.to_dict(orient='records')),'sensitivity':json_safe(sensdf.to_dict(orient='records'))}
    Path(out_path).parent.mkdir(parents=True,exist_ok=True); Path(out_path).write_text(json.dumps(json_safe(result),indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    report_dir=Path('reports'); report_dir.mkdir(parents=True,exist_ok=True)
    rowdf.to_csv(report_dir/'advanced_model_metrics.csv',index=False); impdf.to_csv(report_dir/'permutation_importance.csv',index=False); sensdf.to_csv(report_dir/'sensitivity_analysis.csv',index=False)
    return result

def main():
    p=argparse.ArgumentParser(); p.add_argument('--data',default='data/data.csv'); p.add_argument('--output',default='results/advanced_model_results.json'); p.add_argument('--seeds',nargs='+',type=int,default=SEEDS); a=p.parse_args(); r=run(a.data,a.output,a.seeds); print('Resultados avançados salvos em:',a.output); print('Modelos:',r['metadata']['optional_components'])
if __name__=='__main__': main()
