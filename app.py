from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

# -------------------- Configuration --------------------
CSV_PATH = r"data\DVW_2022.csv"                         # VWC data file
WEATHER_PATH = r"data\weather_data_On_Farm_Project_2022.xlsx"  # Weather data file
OUTPUT_DIR = r"output"                       # <- set to None to disable saving
Y_COL = "vwc"                                # what to plot on the Y axis
TIMESTAMP_COL = "timestamp"                  # use the human-readable timestamp column
DEPTHS_TO_PLOT = [-15, -45, -80]             # center_depth values to plot
EXCLUDE_VWC_OUTLIERS = True                  # skip rows where is_vwc_outlier == True
TITLE_PREFIX = "Soil VWC by Treatment & Subplot with Rainfall"
FIG_SIZE = (12, 8)                           # inches - larger for dual axis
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
    df[TIMESTAMP_COL] = pd.to_datetime(df[TIMESTAMP_COL], errors="coerce")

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
    
    # Remove data points where VWC is 0 (invalid/missing sensor readings)
    df = df[df[Y_COL] != 0]

    # Sort for nice connected lines
    df = df.sort_values([TIMESTAMP_COL])

    return df


def read_weather_data(weather_path: str) -> pd.DataFrame:
    """Read and prepare weather data from Sheet3 of the Excel file"""
    # Read weather data from Sheet3
    df_weather = pd.read_excel(weather_path, sheet_name='Sheet3')
    
    # Clean up the data - skip the header row and rename columns
    df_weather = df_weather.iloc[1:].copy()  # Skip first row which contains column descriptions
    df_weather.columns = ['date', 'precipitation', 'monthly_sum']
    
    # Convert date column to datetime
    df_weather['date'] = pd.to_datetime(df_weather['date'], errors='coerce')
    
    # Convert precipitation to numeric
    df_weather['precipitation'] = pd.to_numeric(df_weather['precipitation'], errors='coerce')
    
    # Drop rows with invalid data
    df_weather = df_weather.dropna(subset=['date', 'precipitation'])
    
    # Sort by date
    df_weather = df_weather.sort_values('date')
    
    return df_weather


def plot_depth(df: pd.DataFrame, depth: float, df_weather: pd.DataFrame, out_dir: Path | None):
    depth_df = df[df["center_depth"] == depth]
    if depth_df.empty:
        print(f"[WARN] No data for center_depth={depth}. Skipping.")
        return

    # Build a group key for legend labels
    depth_df = depth_df.copy()
    depth_df["group"] = depth_df["treatment"].astype(str) + "_sub" + depth_df["subplot"].astype(str)

    # Prepare plot with dual axes
    fig, ax1 = plt.subplots(figsize=FIG_SIZE)
    
    # Plot VWC data on primary axis
    for group_key, g in depth_df.groupby("group", sort=True):
        ax1.plot(g[TIMESTAMP_COL], g[Y_COL], label=group_key, linewidth=1.5)

    ax1.set_title(f"{TITLE_PREFIX} — depth {depth} cm")
    ax1.set_xlabel("Timestamp")
    ax1.set_ylabel("VWC", color='black')
    ax1.legend(title="treatment_subplot", loc="upper left")
    ax1.grid(True, linestyle="--", alpha=0.4)
    
    # Create secondary axis for rainfall
    ax2 = ax1.twinx()
    
    # Filter weather data to match the timeframe of VWC data
    vwc_start = depth_df[TIMESTAMP_COL].min()
    vwc_end = depth_df[TIMESTAMP_COL].max()
    weather_filtered = df_weather[
        (df_weather['date'] >= vwc_start) & 
        (df_weather['date'] <= vwc_end)
    ]
    
    # Plot rainfall as bars on secondary axis
    if not weather_filtered.empty:
        ax2.bar(weather_filtered['date'], weather_filtered['precipitation'], 
                alpha=0.3, color='blue', width=1, label='Rainfall (mm)')
        ax2.set_ylabel('Rainfall (mm)', color='blue')
        ax2.tick_params(axis='y', labelcolor='blue')
        
        # Invert y-axis for rainfall so it appears to fall from top
        ax2.invert_yaxis()
    
    # Add rainfall legend
    ax2.legend(loc="upper right")
    
    plt.tight_layout()

    # Save if requested
    if out_dir is not None:
        out_dir.mkdir(parents=True, exist_ok=True)
        fname = out_dir / f"vwc_depth_{int(depth)}.png"
        plt.savefig(fname, dpi=200)
        print(f"[INFO] Saved: {fname}")

    # Show the figure in interactive runs; comment out if running headless
    # plt.show()
    plt.close()


def main():
    df = read_and_prepare(CSV_PATH)

    # Keep only rows with the desired depths
    df = df[df["center_depth"].isin(DEPTHS_TO_PLOT)]

    # Read weather data
    df_weather = read_weather_data(WEATHER_PATH)

    out_dir = Path(OUTPUT_DIR) if OUTPUT_DIR else None

    # One independent graph per depth
    for d in DEPTHS_TO_PLOT:
        plot_depth(df, d, df_weather, out_dir)


if __name__ == "__main__":
    main()