# End-to-End MLOps with Amazon SageMaker

Complete train-to-production ML workflow for fraud detection: training job → Model Registry → real-time endpoint → data capture → drift baseline (Model Monitor). The deployed model powers the companion [real-time streaming pipeline](https://github.com/omarboukherys/aws-realtime-ml-inference).

## Architecture

```
generate_data.py ──> S3 (train/validation, 3% fraud rate)
        │
        ▼
SageMaker Training Job (XGBoost 1.7, ml.m5.xlarge, scale_pos_weight=32)
        │  model.tar.gz -> S3
        ▼
Model Registry (model package group "fraud-detection", approval workflow)
        │
        ▼
Real-time endpoint (ml.m5.large) ── blue/green update ──> + Data Capture (100% -> S3)
        │                                                        │
        ▼                                                        ▼
Kinesis/Lambda pipeline (companion repo)          Model Monitor baseline (statistics.json + constraints.json)
```

## Pipeline steps (each is a script in `src/`)

| Step                | Script                     | AWS resource                                                                       |
| ------------------- | -------------------------- | ---------------------------------------------------------------------------------- |
| 1. Data generation  | `generate_data.py`         | 20k transactions, 3% fraud, label-first CSV (XGBoost convention)                   |
| 2. Training         | `train.py`                 | SageMaker training job, built-in XGBoost, AUC eval                                 |
| 3. Registration     | `register.py`              | Model Registry: versioned package, approval status                                 |
| 4. Deployment       | `deploy.py`                | Real-time endpoint, ml.m5.large                                                    |
| 5. Monitoring setup | `enable_monitoring.py`     | Blue/green endpoint update enabling 100% data capture                              |
| 6. Drift baseline   | `baseline.py`              | Model Monitor processing job (Spark/Deequ) -> per-feature statistics & constraints |
| 7. Smoke tests      | `predict.py`, `traffic.py` | Endpoint invocations, captured to S3 as JSONL                                      |

## Key ML/ops decisions

- **Class imbalance (3% fraud):** handled with `scale_pos_weight=32` rather than resampling — preserves the true data distribution at inference time.
- **Model Registry with approval status:** governance gate between training and deployment; deploy script consumes the registered package, not the raw artifact.
- **Blue/green endpoint update:** monitoring was enabled by _updating_ the live endpoint config — zero downtime, old instance drained automatically.
- **Data capture at 100%:** demo setting; in production, sample (e.g. 10–20%) to control S3 costs.
- **Known caveat:** synthetic fraud patterns are too separable (validation AUC ≈ 1.0). Realistic overlap between classes is the first roadmap item — a perfect AUC on real data would signal leakage, not success.

## Cost profile

Training job: 109 billable seconds on ml.m5.xlarge ≈ **$0.007**. Baseline job: ~5 min ≈ $0.02. Endpoint: $0.115/h — **deleted after each session** (recreate in ~5 min from the registered model). Everything else: cents.

## Run it

```bash
pip install -r requirements.txt
python src/generate_data.py         # + upload CSVs to your S3 bucket
python src/train.py                 # needs a SageMaker execution role
python src/register.py
python src/deploy.py
python src/enable_monitoring.py
python src/baseline.py
python src/traffic.py               # generate captured traffic
```

## Roadmap

- [ ] Overlapping class distributions for realistic AUC
- [ ] Scheduled Model Monitor (hourly drift checks against the baseline)
- [ ] SageMaker Pipelines definition unifying steps 1-6 as a DAG
- [ ] EventBridge-triggered retraining on drift violation
