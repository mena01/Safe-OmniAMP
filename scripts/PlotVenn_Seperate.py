import os
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Circle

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
# Favorable class = non-hemolytic
hemo_hemopi2 = df["hemopi2_Prediction"].astype(str).str.strip().str.upper() == "NON-HEMOLYTIC"
hemo_macrel  = df["macrel_Hemolytic"].astype(str).str.strip().str.upper() == "NONHEMO"

# Toxicity
# Favorable class = non-toxic
tox_toxinpred3 = df["toxinpred3_Prediction"].astype(str).str.strip().str.upper() == "NON-TOXIN"
tox_toxipep    = pd.to_numeric(df["toxipep_ToxiPep_label"], errors="coerce") == 0

# =========================
# Output folder
# =========================
outdir = "diagrams"
os.makedirs(outdir, exist_ok=True)

def fmt(x):
    return f"{int(x):,}"

# =========================
# Clean fixed-size 2-circle plot
# Larger circles + larger intersection
# =========================
def draw_fixed_venn2_clean(
    left_only,
    overlap,
    right_only,
    left_label,
    right_label,
    title,
    filename,
    left_color="#c9c8ff",
    right_color="#cfe8cf",
    bg="#efefef"
):
    fig, ax = plt.subplots(figsize=(8.6, 8.6))
    fig.patch.set_facecolor(bg)
    ax.set_facecolor(bg)

    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # Title
    ax.text(
        0.5, 0.92, title,
        ha="center", va="center",
        fontsize=28, fontweight="bold"
    )

    # Bigger circles and bigger overlap region
    r = 0.27
    c1 = (0.38, 0.49)
    c2 = (0.62, 0.49)

    ax.add_patch(Circle(c1, r, facecolor=left_color, edgecolor="none", alpha=0.65))
    ax.add_patch(Circle(c2, r, facecolor=right_color, edgecolor="none", alpha=0.65))

    # Numbers
 
    #ax.text(0.18, 0.49, fmt(left_only),  fontsize=20)
    #ax.text(0.40, 0.49, fmt(overlap),    fontsize=20)
    #ax.text(0.68, 0.49, fmt(right_only), fontsize=20)
    
    
    ax.text(0.20, 0.49, fmt(left_only),  ha="center", va="center", fontsize=20)
    ax.text(0.50, 0.49, fmt(overlap),    ha="center", va="center", fontsize=20)
    ax.text(0.78, 0.49, fmt(right_only), ha="center", va="center", fontsize=20)
    # Bottom labels
    # Model labels under circles (BEST STYLE)
    ax.text(c1[0], 0.18, left_label,
            ha="center", va="center",
            fontsize=18, fontweight="bold")

    ax.text(c2[0], 0.18, right_label,
            ha="center", va="center",
            fontsize=18, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(outdir, filename), dpi=300, bbox_inches="tight")
    plt.close()

# =========================
# Bar plots
# =========================
# =========================
# Enhanced bar plots
# =========================
def save_bar_counts(
    favorable_a,
    favorable_b,
    model_a,
    model_b,
    favorable_name,
    unfavorable_name,
    title,
    filename,
    favorable_color="#4C78A8",
    unfavorable_color="#F58518",
    bg="#efefef"
):
    fav_a = int(favorable_a.sum())
    unfav_a = int((~favorable_a).sum())
    fav_b = int(favorable_b.sum())
    unfav_b = int((~favorable_b).sum())

    fig, ax = plt.subplots(figsize=(9, 6.8))
    fig.patch.set_facecolor(bg)
    ax.set_facecolor(bg)

    x = [0, 1]
    width = 0.34

    bars1 = ax.bar(
        [i - width / 2 for i in x],
        [fav_a, fav_b],
        width=width,
        color=favorable_color,
        edgecolor="none",
        label=favorable_name
    )
    bars2 = ax.bar(
        [i + width / 2 for i in x],
        [unfav_a, unfav_b],
        width=width,
        color=unfavorable_color,
        edgecolor="none",
        label=unfavorable_name
    )

    ax.set_xticks(x)
    ax.set_xticklabels([model_a, model_b], fontsize=15)
    ax.set_ylabel("Number of peptides", fontsize=15)
    ax.set_title(title, fontsize=20, fontweight="bold", pad=16)
    ax.set_yscale("log")

    # cleaner axes
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(axis="y", labelsize=13)
    ax.tick_params(axis="x", labelsize=15)

    # light grid
    ax.grid(axis="y", linestyle="--", alpha=0.25)
    ax.set_axisbelow(True)

    # better legend
    leg = ax.legend(
        frameon=True,
        fontsize=13,
        loc="upper center",
        bbox_to_anchor=(0.5, 0.99),
        ncol=2
    )
    leg.get_frame().set_facecolor("white")
    leg.get_frame().set_edgecolor("#cccccc")

    # value labels
    for bars in [bars1, bars2]:
        for bar in bars:
            h = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                h * 1.10,
                fmt(h),
                ha="center",
                va="bottom",
                fontsize=13
            )

    # more headroom
    ax.margins(y=0.18)

    plt.tight_layout()
    plt.savefig(os.path.join(outdir, filename), dpi=300, bbox_inches="tight")
    plt.close()

# =========================
# AMP counts
# =========================
amp_agreement = int((amp_macrel == amp_amplify).sum())
amp_disagreement = int((amp_macrel != amp_amplify).sum())

amp_left_only  = int((amp_macrel & ~amp_amplify).sum())
amp_overlap    = int((amp_macrel & amp_amplify).sum())
amp_right_only = int((~amp_macrel & amp_amplify).sum())

draw_fixed_venn2_clean(
    left_only=amp_disagreement,
    overlap=amp_agreement,
    right_only=amp_disagreement,
    left_label="MACREL",
    right_label="AMPlify",
    title="Overall agreement",
    filename="figure3a_amp_overall_agreement_fixed.png",
    left_color="#c9c8ff",
    right_color="#cfe8cf"
)

draw_fixed_venn2_clean(
    left_only=amp_left_only,
    overlap=amp_overlap,
    right_only=amp_right_only,
    left_label="MACREL",
    right_label="AMPlify",
    title="AMP prediction overlap",
    filename="figure3b_amp_overlap_fixed.png",
    left_color="#c9c8ff",
    right_color="#cfe8cf"
)

save_bar_counts(
    favorable_a=amp_macrel,
    favorable_b=amp_amplify,
    model_a="MACREL",
    model_b="AMPlify",
    favorable_name="AMP",
    unfavorable_name="Non-AMP",
    title="AMP vs non-AMP predictions by each model",
    filename="figure3c_amp_vs_nonamp_fixed.png"
)

# =========================
# Hemolysis counts
# =========================
hemo_agreement = int((hemo_macrel == hemo_hemopi2).sum())
hemo_disagreement = int((hemo_macrel != hemo_hemopi2).sum())

hemo_left_only  = int((hemo_macrel & ~hemo_hemopi2).sum())
hemo_overlap    = int((hemo_macrel & hemo_hemopi2).sum())
hemo_right_only = int((~hemo_macrel & hemo_hemopi2).sum())

draw_fixed_venn2_clean(
    left_only=hemo_disagreement,
    overlap=hemo_agreement,
    right_only=hemo_disagreement,
    left_label="MACREL",
    right_label="HemoPI2",
    title="Overall agreement",
    filename="figure4a_hemo_overall_agreement_fixed.png",
    left_color="#c9c8ff",
    right_color="#cfe8cf"
)

draw_fixed_venn2_clean(
    left_only=hemo_left_only,
    overlap=hemo_overlap,
    right_only=hemo_right_only,
    left_label="MACREL",
    right_label="HemoPI2",
    title="Non-hemolytic prediction overlap",
    filename="figure4b_nonhemolytic_overlap_fixed.png",
    left_color="#c9c8ff",
    right_color="#cfe8cf"
)

save_bar_counts(
    favorable_a=hemo_macrel,
    favorable_b=hemo_hemopi2,
    model_a="MACREL",
    model_b="HemoPI2",
    favorable_name="Non-hemolytic",
    unfavorable_name="Hemolytic",
    title="Hemolytic vs non-hemolytic predictions by each model",
    filename="figure4c_hemo_vs_nonhemo_fixed.png"
)

# =========================
# Toxicity counts
# =========================
tox_agreement = int((tox_toxinpred3 == tox_toxipep).sum())
tox_disagreement = int((tox_toxinpred3 != tox_toxipep).sum())

tox_left_only  = int((tox_toxinpred3 & ~tox_toxipep).sum())
tox_overlap    = int((tox_toxinpred3 & tox_toxipep).sum())
tox_right_only = int((~tox_toxinpred3 & tox_toxipep).sum())

draw_fixed_venn2_clean(
    left_only=tox_disagreement,
    overlap=tox_agreement,
    right_only=tox_disagreement,
    left_label="ToxinPred3",
    right_label="ToxiPep",
    title="Overall agreement",
    filename="figure5a_tox_overall_agreement_fixed.png",
    left_color="#bfe3f5",
    right_color="#cfe8cf"
)

draw_fixed_venn2_clean(
    left_only=tox_left_only,
    overlap=tox_overlap,
    right_only=tox_right_only,
    left_label="ToxinPred3",
    right_label="ToxiPep",
    title="Non-toxic prediction overlap",
    filename="figure5b_nontoxic_overlap_fixed.png",
    left_color="#bfe3f5",
    right_color="#cfe8cf"
)

save_bar_counts(
    favorable_a=tox_toxinpred3,
    favorable_b=tox_toxipep,
    model_a="ToxinPred3",
    model_b="ToxiPep",
    favorable_name="Non-toxic",
    unfavorable_name="Toxic",
    title="Toxic vs non-toxic predictions by each model",
    filename="figure5c_tox_vs_nontox_fixed.png"
)

print("Saved files:")
for f in sorted(os.listdir(outdir)):
    print(" -", f)
