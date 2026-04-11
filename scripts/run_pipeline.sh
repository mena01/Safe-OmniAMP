#!/bin/bash

# ===============================================================
#   FULL AUTOMATED AMP DISCOVERY PIPELINE
#   Runs: MACREL → HemoPI2 → ToxinPred3 → ToxiPep → AMPlify
#   Author: Mena Khalaf
#   Project: Safe-OmniAMP
#   Output naming: <sequence>#_<tool>.<ext>
#   Now with timing for each tool and the whole pipeline
# ===============================================================

INPUT_DIR="$1"

if [ -z "$INPUT_DIR" ]; then
    echo "Usage: bash run_pipeline.sh <folder_with_fasta_files>"
    exit 1
fi

# Simple function to format Thirds as HH:MM:SS
format_time() {
    local T=$1
    printf "%02d:%02d:%02d" $((T/3600)) $(((T%3600)/60)) $((T%60))
}

# CSV for runtimes
CSV_FILE="runtime_log_results_ThirdRun.csv"
echo "file,tool,start_time,end_time,elapsed_Thirds" > "$CSV_FILE"

# Prepare results_ThirdRun folders
mkdir -p results_ThirdRun/macrel
mkdir -p results_ThirdRun/hemopi2
mkdir -p results_ThirdRun/toxinpred3
mkdir -p results_ThirdRun/toxipep
mkdir -p results_ThirdRun/amplify

echo "==============================================="
echo "   STARTING FULL AMP PIPELINE"
echo "   Input directory: $INPUT_DIR"
echo "==============================================="

pipeline_start=$(date +%s)

# Loop through FASTA files
for fasta in "$INPUT_DIR"/*.fasta; do

    file_start=$(date +%s)

    base=$(basename "$fasta" .fasta)
    echo "-----------------------------------------------"
    echo "Processing: $base.fasta"
    echo "-----------------------------------------------"

    # ---------------------------------------------
    # 1️⃣ MACREL
    # ---------------------------------------------
    echo "Running MACREL..."
    macrel_start=$(date +%s)
    macrel_start_human=$(date +"%Y-%m-%d %H:%M:%S")

    macrel peptides \
        --fasta "$fasta" \
        --output "results_ThirdRun/macrel/${base}_macrel" \
        --keep-negatives \
        --force

    macrel_end=$(date +%s)
    macrel_end_human=$(date +"%Y-%m-%d %H:%M:%S")
    macrel_time=$((macrel_end - macrel_start))
    echo "MACREL finished in $(format_time $macrel_time)"

    # Rename key output
    if [ -f "results_ThirdRun/macrel/${base}_macrel/peptides.tsv" ]; then
        mv "results_ThirdRun/macrel/${base}_macrel/peptides.tsv" \
           "results_ThirdRun/macrel/${base}_macrel.tsv"
    fi

    # Log MACREL runtime
    echo "${base}.fasta,MACREL,$macrel_start_human,$macrel_end_human,$macrel_time" >> "$CSV_FILE"

    # ---------------------------------------------
    # 2️⃣ HemoPI2
    # ---------------------------------------------
    echo "[HemoPI2] Running on $fasta ..."
    hemopi_start=$(date +%s)
    hemopi_start_human=$(date +"%Y-%m-%d %H:%M:%S")

    mkdir -p results_ThirdRun/hemopi2

    hemopi2_classification \
        -i "$fasta" \
        -o "${base}_hemopi2.csv" \
        -j 1 \
        -m 4 \
        -t 0.55 \
        -d 2 \
        -wd results_ThirdRun/hemopi2

    hemopi_end=$(date +%s)
    hemopi_end_human=$(date +"%Y-%m-%d %H:%M:%S")
    hemopi_time=$((hemopi_end - hemopi_start))
    echo "HemoPI2 finished in $(format_time $hemopi_time)"

    echo "${base}.fasta,HemoPI2,$hemopi_start_human,$hemopi_end_human,$hemopi_time" >> "$CSV_FILE"

    # ---------------------------------------------
    # 3️⃣ ToxinPred3
    # ---------------------------------------------
    echo "Running ToxinPred3..."
    toxinpred_start=$(date +%s)
    toxinpred_start_human=$(date +"%Y-%m-%d %H:%M:%S")

    toxinpred3 \
        -i "$fasta" \
        -o "results_ThirdRun/toxinpred3/${base}_toxinpred3.csv" \
        -d 2

    toxinpred_end=$(date +%s)
    toxinpred_end_human=$(date +"%Y-%m-%d %H:%M:%S")
    toxinpred_time=$((toxinpred_end - toxinpred_start))
    echo "ToxinPred3 finished in $(format_time $toxinpred_time)"

    echo "${base}.fasta,ToxinPred3,$toxinpred_start_human,$toxinpred_end_human,$toxinpred_time" >> "$CSV_FILE"

    # ---------------------------------------------
    # 4️⃣ ToxiPep 
    # ---------------------------------------------    
    echo "Running ToxiPep..."
    toxipep_start=$(date +%s)
    toxipep_start_human=$(date +"%Y-%m-%d %H:%M:%S")

    OUT_DIR="results_ThirdRun/toxipep"
    mkdir -p "$OUT_DIR"

    fasta_abs=$(realpath "$fasta")
    out_dir_abs=$(realpath "$OUT_DIR")
    out_file="${out_dir_abs}/${base}_toxipep.csv"

    toxipep_run \
        -i "$fasta_abs" \
        -o "$out_file"

    toxipep_end=$(date +%s)
    toxipep_end_human=$(date +"%Y-%m-%d %H:%M:%S")
    toxipep_time=$((toxipep_end - toxipep_start))
    echo "ToxiPep finished in $(format_time $toxipep_time)"

    echo "${base}.fasta,ToxiPep,$toxipep_start_human,$toxipep_end_human,$toxipep_time" >> "$CSV_FILE"

    # ---------------------------------------------
    # 5️⃣ AMPlify
    # ---------------------------------------------
    echo "Running AMPlify..."
    amplify_start=$(date +%s)
    amplify_start_human=$(date +"%Y-%m-%d %H:%M:%S")

    mkdir -p "results_ThirdRun/amplify/${base}"
    AMPlify \
        -s "$fasta" \
        -od "results_ThirdRun/amplify/${base}" \
        -of tsv

    if [ -f "results_ThirdRun/amplify/${base}/predictions.tsv" ]; then
        mv "results_ThirdRun/amplify/${base}/predictions.tsv" \
           "results_ThirdRun/amplify/${base}_amplify.tsv"
    fi

    amplify_end=$(date +%s)
    amplify_end_human=$(date +"%Y-%m-%d %H:%M:%S")
    amplify_time=$((amplify_end - amplify_start))
    echo "AMPlify finished in $(format_time $amplify_time)"

    echo "${base}.fasta,AMPlify,$amplify_start_human,$amplify_end_human,$amplify_time" >> "$CSV_FILE"

    # ---------------------------------------------
    # Per-file total
    # ---------------------------------------------
    file_end=$(date +%s)
    file_time=$((file_end - file_start))
    echo "Finished: $base (total for this FASTA: $(format_time $file_time))"
    echo

done

pipeline_end=$(date +%s)
pipeline_time=$((pipeline_end - pipeline_start))

echo "==============================================="
echo "   ALL TOOLS FINISHED — PIPELINE COMPLETE"
echo "   Total pipeline runtime: $(format_time $pipeline_time)"
echo "   Results saved in: results_ThirdRun/"
echo "==============================================="
