# Valve condition remediation using measured hydraulic cycle phase

Follow-up to research/portfolio_cbm_hydraulics. Original public UCI 447 archive (CC BY 4.0, https://archive.ics.uci.edu/dataset/447/condition+monitoring+of+hydraulic+systems), 2,205 real test-rig cycles. Extract four additional physical channels PS3–PS6 from the original verified archive; retain original ten sensor streams. No labels or stability flags as predictors. 12 predetermined cycle phase bins, 588 features from 14 sensors. Prior file hashes checked; new file hashes recorded.
```sh
unzip -o research-data/portfolio-cbm/source.zip PS3.txt PS4.txt PS5.txt PS6.txt -d research-data/portfolio-cbm/official
python -m pip install numpy==2.3.5 scikit-learn==1.8.0 joblib
python research/portfolio_valve_phase/run.py research-data/portfolio-cbm/official research/portfolio_cbm_hydraulics/results.json research-data/portfolio-cbm/valve_phase
```
Four classifiers selected on original validation groups; selected HGB. Same previous held-out 523 cycles in whole condition groups: 100% balanced accuracy and macro F1, versus 68.93% and 0.61759 prior. Healthy 273/273 vs previous 63/273. All candidate scores and confusion matrices reported. The previous test was inspected and the new sensors reflect physical valve states in the same rig. Perfect retrospective classification is NOT independent field proof. Requires new rig/asset, sensor availability, controlled site replay and operator validation; full cycle required, not real-time warning or autonomous maintenance. No TRL-5 sign-off.

Repository placement: selected research model at `models/hgb.joblib`; other candidates regenerated locally. The complete official archive (~76.6 MB) is held in the local research workspace rather than committed to Git. Exact sensor file hashes in results.json; do not load untrusted serialized model binaries.
