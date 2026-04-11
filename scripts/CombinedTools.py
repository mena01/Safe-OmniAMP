import pandas as pd

# --- Load ---
amplify = pd.read_csv("amplify_all.tsv", sep="\t")
hemopi2 = pd.read_csv("hemopi2_all.csv")
macrel = pd.read_csv("macrel_all.tsv", sep="\t")
toxinpred3 = pd.read_csv("toxinpred3_all.csv")
toxipep = pd.read_csv("toxipep_with_SeqID.csv", header=None)

# --- Fix toxipep ---
toxipep.columns = ["SeqID", "Sequence", "ToxiPep_label", "ToxiPep_score"]
toxipep["Sequence"] = toxipep["Sequence"].str.strip()
toxipep["SeqID"] = toxipep["SeqID"].str.strip()

# --- Standardize IDs ---
amplify = amplify.rename(columns={"Sequence_ID": "SeqID"})
macrel = macrel.rename(columns={"Access": "SeqID"})
toxinpred3 = toxinpred3.rename(columns={"Subject": "SeqID"})

# --- DROP duplicate Sequence columns ---
hemopi2 = hemopi2.drop(columns=["Sequence"], errors="ignore")
macrel = macrel.drop(columns=["Sequence"], errors="ignore")
toxipep = toxipep.drop(columns=["Sequence"], errors="ignore")

# --- Prefix columns ---
def prefix(df, name):
    return df.rename(columns={
        col: f"{name}_{col}" for col in df.columns if col != "SeqID"
    })

amplify = prefix(amplify, "amplify")
hemopi2 = prefix(hemopi2, "hemopi2")
macrel = prefix(macrel, "macrel")
toxinpred3 = prefix(toxinpred3, "toxinpred3")
toxipep = prefix(toxipep, "toxipep")

# --- Merge ---
df = amplify.merge(macrel, on="SeqID", how="outer")
df = df.merge(toxinpred3, on="SeqID", how="outer")
df = df.merge(toxipep, on="SeqID", how="outer")
df = df.merge(hemopi2, on="SeqID", how="outer")

# --- Save ---
df.to_csv("merged_all_tools.csv", index=False)

print("DONE ✅ merged_all_tools.csv created")
