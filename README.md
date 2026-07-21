## 🧬 Safe-OmniAMP Workflow  
**End-to-end computational pipeline for antimicrobial peptide discovery and safety assessment**

---

## 🧬 Workflow

<img width="1173" height="1599" alt="AMP_Pipeline_Workflow" src="https://github.com/user-attachments/assets/2c8ebb35-749c-4654-a73e-d184d98f8d44" />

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

```text
Safe-OmniAMP/
├── data/
│   └── test_data/
│       └── small_test.fasta
├── docker/
│   ├── Dockerfile
│   └── README.md
├── figures/
│   └── AMP_Pipeline_Workflow.png
├── results/
├── scripts/
│   ├── run_pipeline.sh
│   ├── CombinedTools.py
│   ├── Consensusfilters.py
│   └── PlotVenn_Seperate.py
└── README.md
```

---

## 🐳 Docker Installation and Usage

Safe-OmniAMP provides a Docker environment containing the required prediction tools:

- MACREL
- HemoPI2
- ToxinPred3
- ToxiPep
- AMPlify

### 1. Prerequisites

Install Docker Engine and verify that Docker is available:

```bash
sudo docker --version
```

### 2. Clone the repository

```bash
git clone https://github.com/USERNAME/Safe-OmniAMP.git
cd Safe-OmniAMP
```

Replace `USERNAME` with the GitHub account or organization that hosts the repository.

### 3. Build the Docker image

Run the following command from the root directory of the repository:

```bash
sudo docker build \
  -f docker/Dockerfile \
  -t safe-omniamp:1.0 \
  .
```

This creates a Docker image named:

```text
safe-omniamp:1.0
```

The image only needs to be rebuilt when the Dockerfile or software dependencies are changed.

### 4. Prepare the input FASTA files

Place one or more FASTA files inside an input directory:

```text
data/test_data/
└── small_test.fasta
```

Create the directory when necessary:

```bash
mkdir -p Data/test_data
```

Copy a FASTA file into it:

```bash
cp /path/to/input.fasta Data/test_data/
```

Each input file must use the `.fasta` extension.

Example:

```fasta
>peptide_1
GIGKFLHSAKKFGKAFVGEIMNS
>peptide_2
GIGAVLKVLTTGLPALISWIKRKRQQ
```

### 5. Run the prediction pipeline

From the root directory of the repository, run:

```bash
sudo docker run --rm \
  --mount type=bind,src="$PWD",dst=/workspace \
  --workdir /workspace \
  safe-omniamp:1.0 \
  -c 'bash scripts/run_pipeline.sh Data/test_data'
```

The bind mount makes the repository available inside the container and preserves generated results on the host machine.

> **Important:** Linux paths are case-sensitive. Use `data/test_data`, not `Data/test_data`.

### 6. Run the included example

The repository includes an example FASTA file in:

```text
data/example.fasta
```

To process it, run:

```bash
sudo docker run --rm \
  --mount type=bind,src="$PWD",dst=/workspace \
  --workdir /workspace \
  safe-omniamp:1.0 \
  -c 'bash scripts/run_pipeline.sh Data'
```

### 7. Output files

Prediction results are written to:

```text
results/
├── macrel/
├── hemopi2/
├── toxinpred3/
├── toxipep/
└── amplify/
```

Runtime information is written to:

```text
runtime_log_results.csv
```

To list all generated result files:

```bash
find results -type f | sort
```

### 8. Test the installed tools

The following command verifies that all command wrappers are available inside the image:

```bash
sudo docker run --rm safe-omniamp:1.0 -c '
for tool in macrel hemopi2_classification toxinpred3 toxipep_run AMPlify; do
    printf "%-25s" "$tool"
    command -v "$tool" || echo "NOT FOUND"
done
'
```

Expected paths include:

```text
/opt/wrappers/macrel
/opt/wrappers/hemopi2_classification
/opt/wrappers/toxinpred3
/opt/wrappers/toxipep_run
/opt/wrappers/AMPlify
```

---

## 📊 Prediction Outputs

For every input FASTA file, Safe-OmniAMP generates predictions from five tools:

| Analysis | Tool |
|---|---|
| AMP prediction | MACREL |
| AMP prediction | AMPlify |
| Hemolytic activity | MACREL |
| Hemolytic activity | HemoPI2 |
| Toxicity | ToxinPred3 |
| Toxicity | ToxiPep |

The generated outputs can subsequently be processed using the aggregation, consensus-filtering, and visualization scripts in the `scripts/` directory.
