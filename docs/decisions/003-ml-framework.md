# ADR 003: ML Framework Selection

## Status

Accepted

## Context

LibreMonitor needs anomaly detection for manufacturing sensor data. Options range from classical statistical methods to deep learning.

## Decision

We will implement **statistical process control (SPC) first**, with ML as a future enhancement.

## Rationale

1. **Interpretability**: SPC methods (control charts, Western Electric rules) are understood by quality engineers
2. **Regulatory acceptance**: Statistical methods have established validation approaches
3. **Data requirements**: SPC works with small datasets; ML needs significant training data
4. **Auditability**: Statistical thresholds are deterministic and documentable

## Implementation

Phase 1 (Current):
- X-bar and R control charts
- Z-score outlier detection
- Linear trend analysis

Phase 2 (Future):
- scikit-learn for classification
- Isolation Forest for anomaly detection
- LSTM for sequence prediction

## Consequences

- analytics/spc.py implements statistical methods
- models/anomaly_detection/ scaffolds future ML integration
- No ML dependencies in initial release
