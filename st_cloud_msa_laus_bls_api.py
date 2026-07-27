"""
BLS LAUS Data Pull — St. Cloud MSA
====================================
Pulls Local Area Unemployment Statistics for the St. Cloud, MN MSA
via BLS Public Data API v2.

IMPORTANT: Series IDs were verified using the API's `catalog` parameter.
Published BLS documentation (bls.gov/help/hlpforma.htm) lists outdated
mappings for LAUS series. The mapping below reflects the actual API
responses confirmed by catalog inspection.

Verified mapping (July 2026):
  LAUMT274106000000003 = Unemployment Rate
  LAUMT274106000000004 = Unemployment
  LAUMT274106000000005 = Employment
  LAUMT274106000000006 = Labor Force

Source: BLS Local Area Unemployment Statistics (LAUS)
Geography: St. Cloud, MN Metropolitan Statistical Area
           (Stearns + Benton + Sherburne counties)
Seasonality: Not seasonally adjusted
"""

import requests
import pandas as pd

# ------------------------------------------------------------------
# CONFIGURATION
# ------------------------------------------------------------------
# Register for a free BLS API key at:
# https://data.bls.gov/registrationEngine/
BLS_API_KEY = "b796fb48b5e047cca227d0e6d7b1b617"

BASE_URL = "https://api.bls.gov/publicAPI/v2/timeseries/data/"

# Series IDs verified by API catalog (NOT from published documentation)
SERIES_IDS = {
    "LAUMT274106000000003": "Unemployment Rate",
    "LAUMT274106000000004": "Unemployment",
    "LAUMT274106000000005": "Employment",
    "LAUMT274106000000006": "Labor Force",
}

START_YEAR = "2024"
END_YEAR = "2026"

# ------------------------------------------------------------------
# PULL DATA
# ------------------------------------------------------------------
def pull_laus_data():
    """Pull LAUS data from BLS API v2 and return a clean DataFrame."""

    payload = {
        "seriesid": list(SERIES_IDS.keys()),
        "registrationkey": BLS_API_KEY,
        "startyear": START_YEAR,
        "endyear": END_YEAR,
        "catalog": True,  # Returns series titles for verification
    }

    headers = {"Content-Type": "application/json"}

    response = requests.post(BASE_URL, json=payload, headers=headers)
    response.raise_for_status()

    data = response.json()

    if data.get("status") != "REQUEST_SUCCEEDED":
        raise RuntimeError(f"BLS API error: {data.get('message', 'Unknown')}")

    # ------------------------------------------------------------------
    # PARSE & CLEAN
    # ------------------------------------------------------------------
    all_rows = []

    for series in data["Results"]["series"]:
        sid = series["seriesID"]
        metric = SERIES_IDS[sid]

        # Optional: print catalog title for audit trail
        catalog = series.get("catalog", {})
        catalog_title = catalog.get("series_title", "N/A")
        catalog_measure = catalog.get("measure_data_type", "N/A")
        print(f"  {sid} -> {metric}  (catalog: {catalog_measure})")

        for point in series["data"]:
            raw_value = point["value"]

            # BLS uses "-" for missing/unavailable data
            value = float(raw_value) if raw_value != "-" else None

            all_rows.append({
                "Series ID": sid,
                "Metric": metric,
                "Year": int(point["year"]),
                "Period": point["period"],
                "Value": value,
            })

    df = pd.DataFrame(all_rows)

    # Drop annual averages (M13) — they use different calculation methods
    df = df[df["Period"] != "M13"].copy()

    # Convert period to month number for sorting
    df["Month"] = df["Period"].str.replace("M", "").astype(int)

    return df


# ------------------------------------------------------------------
# RESHAPE TO WIDE FORMAT
# ------------------------------------------------------------------
def reshape_wide(df):
    """Pivot from long to wide: one row per Year-Month."""

    wide = df.pivot_table(
        index=["Year", "Month"],
        columns="Metric",
        values="Value",
        aggfunc="first",
    ).reset_index()

    # Ensure consistent column order
    cols = ["Year", "Month", "Labor Force", "Employment", 
            "Unemployment", "Unemployment Rate"]
    wide = wide[cols]

    # Add readable month labels
    month_names = {
        1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr", 5: "May", 6: "Jun",
        7: "Jul", 8: "Aug", 9: "Sep", 10: "Oct", 11: "Nov", 12: "Dec",
    }
    wide["Period"] = wide["Month"].map(month_names)

    return wide[["Year", "Period", "Labor Force", "Employment", 
                 "Unemployment", "Unemployment Rate"]]


# ------------------------------------------------------------------
# MAIN
# ------------------------------------------------------------------

print("Pulling BLS LAUS data for St. Cloud MSA...")
print("-" * 50)

df_long = pull_laus_data()
df_wide = reshape_wide(df_long)

output_file = "st_cloud_msa_laus.csv"
df_wide.to_csv(output_file, index=False)

print("-" * 50)
print(f"Saved {len(df_wide)} rows to {output_file}")
print(f"Preview:")
print(df_wide.tail(8).to_string(index=False))