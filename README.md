# 🧬 Safe-OmniAMP  
**End-to-end computational pipeline for antimicrobial peptide discovery and safety assessment**

---

## 🧬 Workflow

![Safe-OmniAMP Pipeline](figures/pipeline.png)

Safe-OmniAMP is an end-to-end computational pipeline for antimicrobial peptide (AMP) discovery and safety assessment from protein sequences. The workflow integrates in silico digestion, redundancy filtering, multi-model AMP prediction, toxicity and hemolysis assessment, and consensus-based selection of safe and novel AMP candidates.

The Safe-OmniAMP pipeline is optimized for large-scale peptide datasets, enabling high-throughput antimicrobial peptide discovery through integrated multi-model prediction and consensus-based safety filtering.

---

## ⚙️ Features

- High-throughput AMP discovery from large datasets  
- Multi-model prediction framework  
- Safety assessment (toxicity and hemolysis)  
- Consensus-based filtering for high-confidence candidates  
- Automated result aggregation and visualization  
- Fully reproducible workflow  

---

## 🧪 Pipeline Overview

The pipeline consists of the following steps:

1. **Peptide Generation**
   - In silico digestion (e.g., trypsin)

2. **Redundancy Filtering**
   - CD-HIT (≥98% identity)

3. **AMP Prediction**
   - MACREL  
   - AMPlify  

4. **Hemolytic Activity Prediction**
   - MACREL  
   - HemoPI2  

5. **Toxicity Prediction**
   - ToxinPred3  
   - ToxiPep  

6. **Consensus Filtering**
   - AMP ∩ Non-hemolytic ∩ Non-toxic  

7. **Novelty Filtering**
   - Against StarPepDB  

8. **Structural Characterization (optional)**
   - HSPN analysis  

---

## 📁 Repository Structure
