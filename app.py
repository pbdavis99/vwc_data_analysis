from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

# -------------------- Configuration --------------------
CSV_PATH = r"C:\Users\16787\Documents\VWC_Data\HXU.csv"         # <- change this
OUTPUT_DIR = r"C:\Users\16787\Documents\VWC_Data"       # <- set to None to disable saving
Y_COL = "vwc"                                # what to plot on the Y axis
TIMESTAMP_COL = "timestamp"                  # use the human-readable timestamp column
DEPTHS_TO_PLOT = [-15, -45, -80]             # center_depth values to plot
EXCLUDE_VWC_OUTLIERS = True                  # skip rows where is_vwc_outlier == True
TITLE_PREFIX = "Soil VWC by Treatment & Subplot"
FIG_SIZE = (10, 6)                           # inches
# -------------------------------------------------------


def read_and_prepare(csv_path: str) -> pd.DataFrame:
    df = pd.read_csv(csv_path, sep=None, engine="python")  # auto-detect delimiter

    # Ensure expected columns exist
    required_cols = {
        TIMESTAMP_COL, "center_depth", "treatment", "subplot", Y_COL
    }
    missing = required_cols - set(df.columns)
    if missing:
        raise ValueError(f"Missing required column(s): {sorted(missing)}")

    # Parse timestamp; format in sample looks like '6/6/22 17:23'
    # Let pandas infer while assuming month-first typical US format
    df[TIMESTAMP_COL] = pd.to_datetime(df[TIMESTAMP_COL], errors="coerce", infer_datetime_format=True)

    # Coerce types we'll use
    df["center_depth"] = pd.to_numeric(df["center_depth"], errors="coerce")
    # Subplot might be numeric or string; normalize to string for labeling
    df["subplot"] = df["subplot"].astype(str).str.strip()
    df["treatment"] = df["treatment"].astype(str).str.strip()

    # Handle outliers flag if present
    if EXCLUDE_VWC_OUTLIERS and "is_vwc_outlier" in df.columns:
        df = df[df["is_vwc_outlier"].astype(str).str.upper() != "TRUE"]

    # Drop rows with missing essentials
    df = df.dropna(subset=[TIMESTAMP_COL, "center_depth", "treatment", "subplot", Y_COL])

    # Sort for nice connected lines
    df = df.sort_values([TIMESTAMP_COL])

    return df


def plot_depth(df: pd.DataFrame, depth: float, out_dir: Path | None):
    depth_df = df[df["center_depth"] == depth]
    if depth_df.empty:
        print(f"[WARN] No data for center_depth={depth}. Skipping.")
        return

    # Build a group key for legend labels
    depth_df = depth_df.copy()
    depth_df["group"] = depth_df["treatment"].astype(str) + "_sub" + depth_df["subplot"].astype(str)

    # Prepare plot
    plt.figure(figsize=FIG_SIZE)
    ax = plt.gca()

    # Plot each group
    for group_key, g in depth_df.groupby("group", sort=True):
        ax.plot(g[TIMESTAMP_COL], g[Y_COL], label=group_key)

    ax.set_title(f"{TITLE_PREFIX} — depth {depth} cm")
    ax.set_xlabel("Timestamp")
    ax.set_ylabel("VWC")
    ax.legend(title="treatment_subplot", loc="best")
    ax.grid(True, linestyle="--", alpha=0.4)
    plt.tight_layout()

    # Save if requested
    if out_dir is not None:
        out_dir.mkdir(parents=True, exist_ok=True)
        fname = out_dir / f"vwc_depth_{int(depth)}.png"
        plt.savefig(fname, dpi=200)
        print(f"[INFO] Saved: {fname}")

    # Show the figure in interactive runs; comment out if running headless
    plt.show()
    plt.close()


def main():
    df = read_and_prepare(CSV_PATH)

    # Keep only rows with the desired depths
    df = df[df["center_depth"].isin(DEPTHS_TO_PLOT)]

    out_dir = Path(OUTPUT_DIR) if OUTPUT_DIR else None

    # One independent graph per depth
    for d in DEPTHS_TO_PLOT:
        plot_depth(df, d, out_dir)


if __name__ == "__main__":
    main()