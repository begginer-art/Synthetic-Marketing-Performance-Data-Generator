# Synthetic Marketing Performance Data Generator

A Python script that generates a year of **synthetic** daily marketing performance data (impressions, clicks, conversions, spend and video views) across campaigns, data sources and channels. The output is a single CSV meant for building and practising BI dashboards and SQL analysis.

> [!WARNING]
> **This data is not real.** Every number comes from the assumptions in the script. Any trend, seasonality or "best channel" you find in the output was put there on purpose. It is not a business insight.

## What it produces

- **Period:** daily, 2023-01-01 to 2023-12-31 (365 days)
- **Size:** 10,220 rows x 11 columns (365 days x 28 campaign/data-source combinations)
- **File:** `marketing_data(with_name).csv`

| Column | Description |
|---|---|
| `Date` | Day, `YYYY-MM-DD` |
| `Campaign_ID` | `C001` to `C008` |
| `Campaign_Name` | Name mapped from the campaign ID |
| `Data_Source` | Platform the row comes from (8 sources) |
| `Channel` | Programmatic, Paid Search, Paid Social or Organic |
| `Ad_Set` | Always empty (null) in this version |
| `Impressions` | Daily impressions |
| `Clicks` | Daily clicks |
| `Conversions` | Daily conversions |
| `Spend` | Daily spend, rounded to 2 decimals (0 for Organic) |
| `Video_Views` | Daily video views (0 for Paid Search) |

## How the data is generated

1. **Structure.** Each campaign is linked to a few data sources, and each data source belongs to one channel. Every campaign/source pair gets a row for every day.
2. **Impressions.** Expected impressions = channel base volume x campaign strength x monthly factor for the channel x weekday factor x random noise (lognormal, sigma 0.15, centred so it averages 1). The final value is drawn from a Poisson distribution.
3. **Clicks.** Binomial draw on impressions, with a click-through rate of the channel's base rate x a data-source multiplier.
4. **Conversions.** Binomial draw on clicks, with a conversion rate of the channel's base rate x a data-source multiplier x a campaign multiplier.
5. **Spend.** Programmatic and Paid Social are priced per 1,000 impressions (CPM). Paid Search is priced per click (CPC). Both are multiplied by price noise (lognormal, sigma 0.10). Organic has no spend.
6. **Video views.** Binomial draw on impressions (on clicks for Organic) with a fixed probability per channel. Paid Search has none.

### Channel assumptions

| Channel | Base impressions/day | CTR | Conversion rate | Pricing | Video view probability |
|---|---|---|---|---|---|
| Programmatic | 25,000 | 0.15% | 1.5% | $6 CPM | 10.5% |
| Paid Search | 5,000 | 3.5% | 4.5% | $6 CPC | 0% |
| Paid Social | 15,000 | 0.9% | 2.5% | $18 CPM | 12% |
| Organic | 8,000 | 2.5% | 3.5% | none | 6% (of clicks) |

All assumptions are defined at the top of the script as dictionaries, so they are easy to change.

## Patterns built in on purpose

These are in the data because the parameters put them there:

- **Weekdays vs weekends:** weekend volume is 75% of a normal day; Tuesday and Wednesday are the highest (1.15).
- **Seasonality per channel:** for example, Programmatic peaks in August (factor 2.10), Paid Social drops sharply in September (0.30), and Organic grows steadily from 0.80 in January to 1.30 in December.
- **Campaign strength:** ranges from 0.85 (C004) to 1.20 (C003).
- **Spend:** Paid Search has the largest total spend because of the $6 CPC assumption, not because of anything about search itself.

## Reproducibility

The script uses `np.random.default_rng(42)`. Running it twice produces identical CSV files. Changing a parameter, or the order of the random draws in the code, changes every number downstream.

## Checks in the script

- The script prints any data source that is used by a campaign but not mapped to a channel (it should print an empty set).
- CTR and conversion rate must exist for every row and lie between 0 and 1.
- Video-view probability must exist for every row and lie between 0 and 1.
- Video views can never exceed the number of opportunities (impressions, or clicks for Organic).

## Run it

Requirements: Python 3, `pandas`, `numpy`. The script also imports `matplotlib`, which it does not currently use.

```bash
pip install pandas numpy matplotlib
python generate_marketing_data.py
```

Replace `generate_marketing_data.py` with whatever you named the script. The CSV is written to the folder you run it from.

## Limitations

- Days are independent: there is no ad fatigue, budget cap, or carry-over between days.
- Seasonality and multipliers are hand-chosen, not fitted to real data.
- `Ad_Set` is a placeholder column and is empty.
- Only one year (2023) is generated.
