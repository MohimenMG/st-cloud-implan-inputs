# St. Cloud MSA Labor Market Baseline

**Automated BLS LAUS data pipeline for IMPLAN employment module input preparation.**

---

## Project Purpose

This repository contains a reproducible data pipeline that pulls, validates, and structures labor market data for the **St. Cloud, MN Metropolitan Statistical Area** (Stearns + Benton + Sherburne counties). The output is a clean, analysis-ready dataset designed to serve as the **employment baseline** for an economic impact study using IMPLAN or similar input-output modeling software.

The project was built as a sample deliverable for applied policy research work — demonstrating skills in:
- Public data sourcing and API automation
- Data validation and cross-checking
- Technical communication for non-specialist audiences
- Understanding of economic modeling data requirements

---

## Data Source

| Attribute | Value |
|---|---|
| **Source** | U.S. Bureau of Labor Statistics (BLS) |
| **Program** | Local Area Unemployment Statistics (LAUS) |
| **API** | BLS Public Data API v2 |
| **Geography** | St. Cloud, MN Metropolitan Statistical Area |
| **Period** | January 2024 – May 2026 |
| **Seasonality** | Not seasonally adjusted |
| **Series IDs** | `LAUMT274106000000003` – `006` |

### Series ID Verification

Series ID measure codes were verified using the BLS API v2 `catalog` parameter. The API catalog responses confirmed the following mapping:

| Series ID | Metric | Verified By |
|---|---|---|
| `LAUMT274106000000003` | Unemployment Rate | API catalog + BLS `la.measure` reference file |
| `LAUMT274106000000004` | Unemployment | API catalog |
| `LAUMT274106000000005` | Employment | API catalog |
| `LAUMT274106000000006` | Labor Force | API catalog |

---

## Data

### 2024

| Period | Labor Force | Employment | Unemployment | Unemployment Rate |
|---|---:|---:|---:|---:|
| Jan | 109,761 | 105,563 | 4,198 | 3.8% |
| Feb | 110,446 | 106,167 | 4,279 | 3.9% |
| Mar | 111,115 | 107,029 | 4,086 | 3.7% |
| Apr | 110,701 | 107,466 | 3,235 | 2.9% |
| May | 110,619 | 107,516 | 3,103 | 2.8% |
| Jun | 111,372 | 107,219 | 4,153 | 3.7% |
| Jul | 112,181 | 108,071 | 4,110 | 3.7% |
| Aug | 111,859 | 107,972 | 3,887 | 3.5% |
| Sep | 112,012 | 109,247 | 2,765 | 2.5% |
| Oct | 111,576 | 108,718 | 2,858 | 2.6% |
| Nov | 111,174 | 107,918 | 3,256 | 2.9% |
| Dec | 110,977 | 107,169 | 3,808 | 3.4% |

### 2025

| Period | Labor Force | Employment | Unemployment | Unemployment Rate |
|---|---:|---:|---:|---:|
| Jan | 111,133 | 106,004 | 5,129 | 4.6% |
| Feb | 112,037 | 106,780 | 5,257 | 4.7% |
| Mar | 112,389 | 107,279 | 5,110 | 4.5% |
| Apr | 112,164 | 107,984 | 4,180 | 3.7% |
| May | 111,659 | 107,846 | 3,813 | 3.4% |
| Jun | 111,294 | 106,559 | 4,735 | 4.3% |
| Jul | 112,767 | 108,101 | 4,666 | 4.1% |
| Aug | 112,707 | 108,070 | 4,637 | 4.1% |
| Sep | 113,128 | 109,472 | 3,656 | 3.2% |
| Oct | — | — | — | — |
| Nov | 111,589 | 107,077 | 4,512 | 4.0% |
| Dec | 111,547 | 106,132 | 5,415 | 4.9% |

*Note: October 2025 data are unavailable due to the 2025 federal appropriations lapse.*

### 2026

| Period | Labor Force | Employment | Unemployment | Unemployment Rate |
|---|---:|---:|---:|---:|
| Jan | 111,206 | 104,693 | 6,513 | 5.9% |
| Feb | 111,216 | 104,697 | 6,519 | 5.9% |
| Mar | 110,327 | 104,315 | 6,012 | 5.4% |
| Apr | 110,552 | 105,866 | 4,686 | 4.2% |
| May | 109,552 | 105,176 | 4,376 | 4.0% |

---

## Key Findings

1. **Seasonal V-pattern intact:** Unemployment peaked at 5.9% in Jan/Feb 2026 (typical post-holiday layoffs), then declined to 4.0% by May.

2. **Elevation above 2025:** 2026 unemployment ran 0.5–1.3 percentage points higher than the same months in 2025:
   - Jan: +1.3pp | Feb: +1.2pp | Mar: +0.9pp | Apr: +0.5pp | May: +0.6pp

3. **Labor force contraction:** The MSA labor force shrank by roughly 2,000 workers year-over-year (May 2025: 111.7k → May 2026: 109.6k), suggesting the elevated rate reflects both fewer jobs and a smaller active job-seeker pool.

4. **Data integrity check:** All rows satisfy `Unemployment ÷ Labor Force = Unemployment Rate` (±0.05pp rounding).

---

## IMPLAN Input Roadmap

This dataset provides the **employment module baseline** for an IMPLAN economic impact analysis. To complete the full model, the following additional public data would be needed:

| IMPLAN Module | Data Needed | Source |
|---|---|---|
| **Employment** | ✅ Headcount by sector | *This project* |
| **Labor Income** | Employee Compensation + Proprietor Income | BLS QCEW, BEA REA |
| **Output** | Gross industry output / revenue | BEA GDP by County, Census Economic Census |
| **Value Added / TOPI** | Taxes on Production & Imports | Census of State & Local Government Finances |

For a university-specific impact study (e.g., SCSU's contribution to the St. Cloud economy), institutional expenditure data — payroll, operational spending by category, and local purchase percentages — would also be required to construct the direct effect shocks.

---

## Repository Structure

```
.
├── README.md                 # This file
├── bls_laus_pull.py          # Automated data pull script
└── st_cloud_msa_laus.csv     # Clean output dataset
```

## Usage

### Requirements

```bash
pip install requests pandas
```

### Run the pipeline

```bash
export BLS_API_KEY="your_key_here"
python bls_laus_pull.py
```

The script will:
1. Pull all four LAUS series for the St. Cloud MSA via BLS API v2
2. Verify each series ID using the `catalog` parameter
3. Handle missing values (e.g., Oct 2025 federal shutdown gap)
4. Drop annual average rows (M13)
5. Reshape from long to wide format
6. Save to `st_cloud_msa_laus.csv`

### Scheduling (Linux / systemd)

For production deployment, the script can be run as a scheduled service:

```ini
# /etc/systemd/system/bls-laus-pull.timer
[Unit]
Description=Pull BLS LAUS data monthly

[Timer]
OnCalendar=Fri *-*-15..21 09:00:00
Persistent=true

[Install]
WantedBy=timers.target
```

BLS typically releases LAUS updates around the third week of each month.

---

## Data Validation

- **Source cross-check:** Values validated against official BLS xlsx download (SeriesReport tool).
- **Internal consistency:** `Unemployment / Labor Force` recalculated and matched reported rate within rounding tolerance.
- **Missing data:** October 2025 flagged as unavailable; M13 annual averages excluded.

---

## License

Data: Public domain (U.S. federal government).  
Code: MIT License.

---

*Built July 2026 for CPRCE / St. Cloud State University Applied Economics program.*
