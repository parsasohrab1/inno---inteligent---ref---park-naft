"""Hydraulic rig condition classification; hold out entire fault combinations."""
import argparse, hashlib, json
from pathlib import Path
import joblib
import numpy as np
import sklearn
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.dummy import DummyClassifier
from sklearn.metrics import balanced_accuracy_score, f1_score, confusion_matrix
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

SENSORS = ("FS1","FS2","TS1","TS2","TS3","TS4","VS1","EPS1","PS1","PS2")
TARGETS = ("cooler","valve","pump_leakage","accumulator")
STATS = ("mean","std","min","max","q10","q90","first_half_mean","second_half_mean")

def main(root, out):
    out.mkdir(parents=True, exist_ok=True)
    p = np.loadtxt(root/"profile.txt", dtype=int)
    if p.shape != (2205,5): raise ValueError("unexpected label shape")
    features, hashes = [], {}
    for sensor in SENSORS:
        f = root/(sensor+".txt")
        hashes[f.name] = hashlib.sha256(f.read_bytes()).hexdigest()
        a = np.loadtxt(f)
        if a.shape[0] != len(p) or not np.isfinite(a).all(): raise ValueError(sensor)
        h = a.shape[1]//2
        features.append(np.column_stack([a.mean(1),a.std(1),a.min(1),a.max(1),
                      np.quantile(a,.1,axis=1),np.quantile(a,.9,axis=1),
                      a[:,:h].mean(1),a[:,h:].mean(1)]))
    hashes["profile.txt"] = hashlib.sha256((root/"profile.txt").read_bytes()).hexdigest()
    X = np.concatenate(features,axis=1)
    y = p[:,:4]
    _,groups = np.unique(y,axis=0,return_inverse=True)
    # Choose split using class availability only, never model scores.
    def covers(ix):
        return all(set(y[ix,j])==set(y[:,j]) for j in range(4))
    for trv,te in GroupShuffleSplit(n_splits=100,test_size=.2,random_state=42).split(X,groups=groups):
        if not (covers(trv) and covers(te)): continue
        for tr0,va0 in GroupShuffleSplit(n_splits=100,test_size=.25,random_state=43).split(X[trv],groups=groups[trv]):
            tr,va=trv[tr0],trv[va0]
            if covers(tr) and covers(va): break
        else: continue
        break
    else: raise RuntimeError("no group split with all labels")
    assert not(set(groups[tr])&set(groups[va]) or set(groups[tr])&set(groups[te]) or set(groups[va])&set(groups[te]))
    results = {"source":"UCI Condition monitoring of hydraulic systems 447, measured test rig; CC BY 4.0",
      "file_sha256":hashes,"rows":len(X),"feature_names":[s+"_"+v for s in SENSORS for v in STATS],
      "split":{"policy":"entire four-condition combinations held out, fixed seeded split with class coverage",
        "counts":{k:len(v) for k,v in (("train",tr),("validation",va),("test",te))},
        "group_ids":{k:np.unique(groups[v]).tolist() for k,v in (("train",tr),("validation",va),("test",te))}},
      "targets":{},"limits":"One rig, controlled cycles; not field refinery or independent asset validation. Labels and stability flag excluded from features. Group-level holdout does not eliminate all same-rig dependencies.",
      "runtime":{"numpy":np.__version__,"sklearn":sklearn.__version__}}
    def score(y0,pred):
        return {"balanced_accuracy":float(balanced_accuracy_score(y0,pred)),
                "macro_f1":float(f1_score(y0,pred,average="macro",zero_division=0))}
    for j,target in enumerate(TARGETS):
        models={"majority":DummyClassifier(strategy="most_frequent"),
          "logistic":make_pipeline(StandardScaler(),LogisticRegression(max_iter=2000,class_weight="balanced",random_state=42)),
          "extra_trees":ExtraTreesClassifier(n_estimators=160,min_samples_leaf=2,class_weight="balanced",random_state=42,n_jobs=2)}
        vscore={n:score(y[va,j],m.fit(X[tr],y[tr,j]).predict(X[va])) for n,m in models.items()}
        selected=max(("logistic","extra_trees"), key=lambda n:vscore[n]["balanced_accuracy"])
        test={}
        for n,m in models.items():
            m.fit(X[trv],y[trv,j])
            pred=m.predict(X[te])
            test[n]=score(y[te,j],pred)
            if n==selected:
                test[n]["confusion_matrix"]=confusion_matrix(y[te,j],pred,labels=m.classes_).tolist()
                test[n]["classes"]=m.classes_.tolist()
            if n!="majority": joblib.dump(m,out/(target+"_"+n+".joblib"),compress=3)
        results["targets"][target]={"selected":selected,"validation":vscore,"test":test}
    (out/"results.json").write_text(json.dumps(results,indent=2)+"\n")
    print(json.dumps({k:{"selected":v["selected"],"test":v["test"][v["selected"]]} for k,v in results["targets"].items()},indent=2))

if __name__=="__main__":
    a=argparse.ArgumentParser()
    a.add_argument("data",type=Path);a.add_argument("out",type=Path)
    p=a.parse_args();main(p.data,p.out)
