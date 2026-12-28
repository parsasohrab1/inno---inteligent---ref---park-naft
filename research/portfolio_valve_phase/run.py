"""Hydraulic valve severity: phase-aware features on official measured test rig; retrospective remediation."""
import argparse,hashlib,json
from pathlib import Path
import joblib
import numpy as np
import sklearn
from sklearn.ensemble import ExtraTreesClassifier, HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import balanced_accuracy_score,f1_score,confusion_matrix

SENSORS=("FS1","FS2","TS1","TS2","TS3","TS4","VS1","EPS1","PS1","PS2","PS3","PS4","PS5","PS6")
def extract(root):
    p=np.loadtxt(root/"profile.txt",dtype=int)
    if p.shape!=(2205,5):raise ValueError("unexpected label shape")
    X=[];names=[];hashes={}
    for s in SENSORS:
        f=root/(s+".txt");hashes[f.name]=hashlib.sha256(f.read_bytes()).hexdigest();a=np.loadtxt(f)
        if len(a)!=len(p) or not np.isfinite(a).all():raise ValueError(s)
        # 12 fixed phase bins over full 60-second cycle. No label information.
        bins=np.array_split(a,12,axis=1)
        vals=[a.mean(1),a.std(1),a.min(1),a.max(1),np.quantile(a,.1,axis=1),np.quantile(a,.9,axis=1)]
        labels=["mean","std","min","max","q10","q90"]
        for i,b in enumerate(bins):
            vals.extend([b.mean(1),b.std(1),b[:,-1]-b[:,0]])
            labels.extend([f"phase{i}_mean",f"phase{i}_std",f"phase{i}_delta"])
        X.append(np.column_stack(vals));names.extend([s+"_"+v for v in labels])
    hashes["profile.txt"]=hashlib.sha256((root/"profile.txt").read_bytes()).hexdigest()
    return np.concatenate(X,axis=1),p,names,hashes

def score(y,p):
    classes=np.unique(y);cm=confusion_matrix(y,p,labels=classes)
    return {"balanced_accuracy":float(balanced_accuracy_score(y,p)),"macro_f1":float(f1_score(y,p,average="macro",zero_division=0)),
        "confusion_matrix":cm.tolist(),"classes":classes.tolist(),"healthy_recall":float(cm[-1,-1]/cm[-1].sum())}
def main(root,previous,out):
    old=json.loads(previous.read_text());X,p,names,hashes=extract(root)
    for k,v in old["file_sha256"].items():
        if hashes.get(k)!=v:raise ValueError(f"prior data mismatch: {k}")
    _,g=np.unique(p[:,:4],axis=0,return_inverse=True)
    split={k:np.flatnonzero(np.isin(g,ids)) for k,ids in old["split"]["group_ids"].items()}
    tr,va,te=(split[k] for k in ("train","validation","test"))
    assert not(set(g[tr])&set(g[va]) or set(g[tr])&set(g[te]) or set(g[va])&set(g[te]))
    assert len(tr)+len(va)+len(te)==len(X)
    y=p[:,1];out.mkdir(parents=True,exist_ok=True)
    candidates={"logistic":make_pipeline(StandardScaler(),LogisticRegression(max_iter=2500,class_weight="balanced",random_state=42)),
        "rbf_svc":make_pipeline(StandardScaler(),SVC(C=4,gamma="scale",class_weight="balanced",random_state=42)),
        "extra_trees":ExtraTreesClassifier(n_estimators=180,min_samples_leaf=2,class_weight="balanced",random_state=42,n_jobs=2),
        "hgb":HistGradientBoostingClassifier(max_leaf_nodes=15,min_samples_leaf=12,max_iter=150,class_weight="balanced",random_state=42)}
    val={name:score(y[va],m.fit(X[tr],y[tr]).predict(X[va])) for name,m in candidates.items()}
    selected=max(val,key=lambda k:val[k]["balanced_accuracy"])
    full=np.concatenate([tr,va]);test={}
    for n,m in candidates.items():
        m.fit(X[full],y[full]);pred=m.predict(X[te]);test[n]=score(y[te],pred)
        path=out/(n+".joblib");joblib.dump({"model":m,"feature_names":names,"research_only":True},path,compress=3)
        assert np.array_equal(joblib.load(path)["model"].predict(X[te]),pred)
    result={"dataset":"Official UCI 447 measured cyclic hydraulic system, CC BY 4.0","rows":len(X),"feature_names":names,
       "file_sha256":hashes,"split":old["split"],"selected":selected,"validation":val,"retrospective_test":test,
       "previous_selected_test":old["targets"]["valve"]["test"][old["targets"]["valve"]["selected"]],
       "protocol":"Same prior condition-combination group split; train/validation only for selection, refit on train+val. Test group previously inspected in earlier experiment; not new independent confirmation. Added PS3–PS6 and phase features, never use any label as input.",
       "limits":"One measured rig, full 60-second cycle needed, no new independent rig/field validation or autonomous maintenance. Only research candidate; no TRL5 claim.",
       "runtime":{"numpy":np.__version__,"sklearn":sklearn.__version__}}
    (out/"results.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    print(json.dumps({"selected":selected,"old":result["previous_selected_test"],"new":test[selected],"validation":{n:v["balanced_accuracy"] for n,v in val.items()}},indent=2))
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("data",type=Path);a.add_argument("previous",type=Path);a.add_argument("out",type=Path);p=a.parse_args();main(p.data,p.previous,p.out)
