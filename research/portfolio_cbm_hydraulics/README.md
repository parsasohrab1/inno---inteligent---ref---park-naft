# Condition-based maintenance on measured hydraulic rig cycles — 2026-12-28

UCI Condition monitoring of hydraulic systems, dataset 447: https://archive.ics.uci.edu/dataset/447/condition+monitoring+of+hydraulic+systems. Official 76.6 MB zip downloaded; extract the following subset of physical sensor matrices and labels. Cite ZeMA / UCI and original authors; CC BY 4.0.
```sh
mkdir -p research-data/portfolio-cbm/official
curl -fL 'https://archive.ics.uci.edu/static/public/447/condition+monitoring+of+hydraulic+systems.zip' -o research-data/portfolio-cbm/source.zip
unzip -o research-data/portfolio-cbm/source.zip profile.txt FS1.txt FS2.txt TS1.txt TS2.txt TS3.txt TS4.txt VS1.txt EPS1.txt PS1.txt PS2.txt -d research-data/portfolio-cbm/official
python -m pip install numpy==2.3.5 scikit-learn==1.8.0 joblib
python research/portfolio_cbm_hydraulics/run.py research-data/portfolio-cbm/official research-data/portfolio-cbm/model_outputs
```
2,205 measured 60-second cycles, ten physical sensors, 80 statistical features. Entire combinations of four component conditions are held out from training; labels and stability flag excluded from features. Training 1,377, validation 305, held-out test 523. Majority baseline, balanced logistic regression and ExtraTrees; selected on validation balanced accuracy only. Eight fitted classifiers saved locally; exact sensor file hashes, split groups, test scores and confusion matrices in results.json.

| Target | Selected | Test balanced accuracy | Macro F1 |
|---|---|---:|---:|
| Cooler | Logistic | 0.9896 | 0.9804 |
| Valve | Logistic | 0.6893 | 0.6176 |
| Pump leakage | Logistic | 0.9964 | 0.9977 |
| Accumulator | ExtraTrees | 0.8763 | 0.8161 |

Valve model shows severe misclassification of healthy class: 63/273 correct, 210/273 classified as 90% valve condition. Do not deploy or make autonomous maintenance decisions on these results. Same physical rig is used throughout; no field asset or refinery proof. Need representative refinery historian, work-order labels, independent equipment holdout, operator acceptance and safe advisory integration before TRL-5. Raw data and fitted weights are local/reproducible, not stored in Git.
