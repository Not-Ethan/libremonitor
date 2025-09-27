# Anomaly Detection Models

This directory is reserved for machine learning models for anomaly detection.

## Current Status

Phase 1 (Implemented):
- Statistical Process Control (SPC) methods
- Z-score outlier detection
- Control chart analysis

## Future Roadmap

Phase 2 (Planned):
- [ ] scikit-learn Isolation Forest
- [ ] One-class SVM for novelty detection
- [ ] LSTM for time-series prediction

## Model Requirements

When adding models:
1. Document training data requirements
2. Include validation evidence
3. Version models with metadata
4. Log predictions to audit trail

## Directory Structure (Future)

```
models/anomaly_detection/
├── isolation_forest/
│   ├── model.pkl
│   ├── metadata.json
│   └── validation_report.md
├── lstm/
│   ├── model.h5
│   ├── metadata.json
│   └── validation_report.md
└── README.md
```
