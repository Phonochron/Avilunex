# Product requirements

## Executive summary and problem
Avilunex is a planned computer vision system for observing poultry in camera views. Manual observation can be time-consuming and inconsistent; occlusion, lighting and camera coverage make automated observations uncertain.

## Users, objectives and MVP
Farm operators need a view of visible chickens and spatial concentration; ML engineers need reproducible evaluation. The MVP aims to analyze images, show visible detections and counts, and provide interpretable spatial summaries and evaluation reports. These are proposed outcomes, not verified results.

## Features and acceptance criteria
1. **Detection:** display boxes and confidence for visible chickens; evaluate against held-out annotations.
2. **Counting:** report count of visible detections and compare with annotated counts; label as visible count, never total population.
3. **Density mapping:** display a relative spatial map with its coordinate system, calculation and limitations described.
4. **Crowding indicator:** show a configurable, explained proxy and its uncertainty; do not claim validated welfare measurement.
5. **Video intelligence:** process supported video frames with timestamps and disclose sampling and limitations. Deferred from accelerated MVP.
6. **Model performance lab:** compare reproducible runs on the same held-out protocol with precision, recall, detection mAP and count error, including per-condition limitations.

## Requirements and success measures
Inputs, processing failures, model version and configuration must be identifiable. Outputs must be traceable, usable and clearly labeled; secure handling, reproducible runs, maintainability and accessibility are required. Proposed measures are held-out detection precision/recall/mAP, count MAE, latency and usability feedback; numeric targets await data and baseline evidence. No performance has been measured.

## Assumptions, limitations and risks
Camera coverage, occlusion, lighting, domain shift, annotation errors and dataset rights can limit use. ChickenDet from ChickenVerse is the primary dataset candidate. See the [dataset card](DATASET_CARD.md) for provenance, use restrictions and the readiness decision. No feature replaces veterinary judgment or measures welfare by itself.

## Out of scope
Autonomous interventions, medical diagnosis, validated welfare assessment, total population inference from incomplete views, and production deployment are outside the initial MVP.
