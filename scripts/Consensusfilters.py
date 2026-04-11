import os
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# =========================
# Load data
# =========================
df = pd.read_csv("merged_all_tools.csv")

# =========================
# Normalize labels
# =========================
# AMP
amp_amplify = df["amplify_Prediction"].astype(str).str.strip().str.upper() == "AMP"
amp_macrel  = df["macrel_is_AMP"].astype(str).str.strip().str.upper() == "TRUE"

# Hemolysis
# favorable = non-hemolytic
hemo_hemopi2 = df["hemopi2_Prediction"].astype(str).str.strip().str.upper() == "NON-HEMOLYTIC"
hemo_macrel  = df["macrel_Hemolytic"].astype(str).str.strip().str.upper() == "NONHEMO"

# Toxicity
# favorable = non-toxic
tox_toxinpred3 = df["toxinpred3_Prediction"].astype(str).str.strip().str.upper() == "NON-TOXIN"
tox_toxipep    = pd.to_numeric(df["toxipep_ToxiPep_label"], errors="coerce") == 0

# =========================
# Consensus filters
# =========================
consensus_amp = amp_macrel & amp_amplify
consensus_nonhemo = hemo_macrel & hemo_hemopi2
consensus_nontox = tox_toxinpred3 & tox_toxipep

# Stepwise filtering
all_peptides = len(df)
step2_amp = int(consensus_amp.sum())
step3_amp_nonhemo = int((consensus_amp & consensus_nonhemo).sum())
step4_final = int((consensus_amp & consensus_nonhemo & consensus_nontox).sum())

# =========================
# Labels and values
# =========================
labels = [
    "All peptides",
    "Consensus AMP\n(MACREL ∩ AMPlify)",
    "Consensus AMP\n+ non-hemolytic",
    "Consensus AMP\n+ non-hemolytic\n+ non-toxic"
]
values = [all_peptides, step2_amp, step3_amp_nonhemo, step4_final]

print("Real counts used:")
for lab, val in zip(labels, values):
    print(f"{lab}: {val:,}")

# =========================
# Output folder
# =========================
outdir = "diagrams"
os.makedirs(outdir, exist_ok=True)

# =========================
# Plot
# =========================
fig, ax = plt.subplots(figsize=(11, 5.5))
bg = "#f2f2f2"
fig.patch.set_facecolor(bg)
ax.set_facecolor(bg)

x = np.arange(len(labels))
bars = ax.bar(x, values, width=0.6, color="#8bb9df", edgecolor="none")

# Log scale
ax.set_yscale("log")
ax.set_ylabel("Number of peptides (log scale)", fontsize=13)
ax.set_title("Consensus-based filtering of brown algal peptides", fontsize=15, pad=10)

# X labels
ax.set_xticks(x)
ax.set_xticklabels(labels, fontsize=11)

# Cleaner style
ax.spines["top"].set_visible(True)
ax.spines["right"].set_visible(True)
ax.tick_params(axis="y", labelsize=11)
ax.grid(False)

# Add value labels
for bar, val in zip(bars, values):
    ax.text(
        bar.get_x() + bar.get_width() / 2,
        val * 1.08,
        f"{val:,}",
        ha="center",
        va="bottom",
        fontsize=11,
        fontweight="bold",
        color="#444444"
    )

# Add arrows between stages
arrow_y = max(values) * 1.1
for i in range(len(values) - 1):
    ax.annotate(
        "",
        xy=(x[i+1] - 0.3, arrow_y),
        xytext=(x[i] + 0.3, arrow_y),
        arrowprops=dict(arrowstyle="->", lw=1.6, color="black")
    )

# Give some top headroom for arrows and labels
ax.set_ylim(min(values) / 1.5, max(values) * 2)

plt.tight_layout()
outfile = os.path.join(outdir, "figure6_stepwise_consensus_filtering.png")
plt.savefig(outfile, dpi=300, bbox_inches="tight")
plt.show()

print(f"\nSaved: {outfile}")
