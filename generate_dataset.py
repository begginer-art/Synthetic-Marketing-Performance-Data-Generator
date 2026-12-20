import pandas  as pd
import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(42)


dates = pd.date_range(
    start='2023-01-01',
    end='2023-12-31',
    freq='D'
)

channels = [
    'Programmatic',
    'Paid Search',
    'Paid Social',
    'Organic'
]
campaign_names = {
    "C001": "Business-focused zero tolerance architecture",
    "C002": "Integrated dedicated contingency",
    "C003": "Centralized modular throughput",
    "C004": "Persistent 24/7 attitude",
    "C005": "Profound intangible policy",
    "C006": "Networked value-added time-frame",
    "C007": "Automated uniform software",
    "C008": "Cross-platform static hierarchy"
}
campaign_strength ={
    "C001": 1.15,
    "C002": 0.90,
    "C003": 1.20,
    "C004": 0.85,
    "C005": 1.10,
    "C006": 0.95,
    "C007": 0.90,
    "C008": 1.05
}
campaign_sources = {
    'C001':['Facebook','LinkedIn Ads','Google Search Ads 360','Organic Analytics'],
    'C002':['StackAdapt','Google Display & Video 360','Facebook'],
    'C003':['Google Search Ads 360', 'Bing Ads', 'LinkedIn Ads','Organic Analytics'],
    'C004':['Amazon Sizmek', 'StackAdapt', 'Facebook'],
    'C005':['Google Display & Video 360', 'Google Search Ads 360', 'LinkedIn Ads','Organic Analytics'],
    'C006':['Amazon Sizmek', 'Bing Ads', 'Facebook'],
    'C007':['StackAdapt', 'Google Display & Video 360', 'Bing Ads','Organic Analytics'],
    'C008':['Amazon Sizmek', 'Google Search Ads 360', 'LinkedIn Ads']
}
source_channels = {
    'Amazon Sizmek': 'Programmatic',
    'StackAdapt': 'Programmatic',
    'Google Display & Video 360': 'Programmatic',
    'Google Search Ads 360': 'Paid Search',
    'Bing Ads': 'Paid Search',
    'Facebook': 'Paid Social',
    'LinkedIn Ads': 'Paid Social',
    'Organic Analytics': 'Organic'
}

unique_sources = set(
    source for sources in campaign_sources.values() for source in sources
)
mapped_sources = set(source_channels.keys())
print(unique_sources-mapped_sources)

monthly_factors = {
    "Programmatic": [
        1.00, 0.75, 1.25, 0.80, 1.55, 0.90,1.25, 2.10, 1.40, 0.90, 1.10, 1.20
    ],
    "Paid Search": [
        0.70, 1.20, 1.80, 0.90, 0.80, 0.85,1.15, 1.20, 0.80, 1.70, 1.00, 1.50
    ],
    "Paid Social": [
        0.50, 0.40, 0.80, 1.30, 0.90, 1.10,1.50, 1.55, 0.30, 1.20, 0.60, 0.80
    ],
    "Organic": [
        0.80, 0.82, 0.85, 0.90, 0.95, 1.00,1.05, 1.10, 1.15, 1.20, 1.25, 1.30
    ]
}


weekday_factors = {
    0: 1.10,
    1: 1.15,
    2: 1.15,
    3: 1.10,
    4: 1.00,
    5: 0.75,
    6: 0.75
}

campaign_source_rows = []

for campaign, sources in campaign_sources.items():
    for source in sources:
        campaign_source_rows.append({
            'Campaign_ID': campaign,
            'Data_Source': source,
            'Channel': source_channels[source],
            'Campaign_Strength':campaign_strength[campaign]
        })

campaign_source_df = pd.DataFrame(campaign_source_rows)

df = dates.to_frame(name='Date').merge(campaign_source_df,how='cross')
#df.index +=1
df['Campaign_Name']= df['Campaign_ID'].map(campaign_names)
channel_perm = {
        'Programmatic':{
            'ctr':0.0015,
            'cpm':6,
            'conversion_rate':0.015,
            'impressions': 25000
        },
        'Paid Search':{
            'ctr':0.035,
            'cpc':6,
            'conversion_rate':0.045,
            'impressions': 5000
        },
        'Paid Social':{
            'ctr':0.009,
            'cpm':18,
            'conversion_rate':0.025,
            'impressions': 15000
        },
        'Organic':{
            'ctr':0.025,
            'conversion_rate':0.035,
            'impressions': 8000
        }
}
source_ctr_multi = {
    "Amazon Sizmek": 0.90,
    "StackAdapt": 1.10,
    "Google Display & Video 360": 1.00,
    "Google Search Ads 360": 1.10,
    "Bing Ads": 0.90,
    "Facebook": 1.10,
    "LinkedIn Ads": 0.90,
    "Organic Analytics": 1.00
}


source_cvr_multi = {
    "Amazon Sizmek": 0.90,
    "StackAdapt": 1.10,
    "Google Display & Video 360": 1.00,
    "Google Search Ads 360": 1.05,
    "Bing Ads": 0.95,
    "Facebook": 0.85,
    "LinkedIn Ads": 1.20,
    "Organic Analytics": 1.00
}


campaign_cvr_multi = {
    "C001": 1.10,
    "C002": 0.85,
    "C003": 1.15,
    "C004": 0.90,
    "C005": 1.10,
    "C006": 1.00,
    "C007": 0.95,
    "C008": 1.05
}

df['Base_Impressions'] = df['Channel'].map(
    lambda channel: channel_perm[channel]['impressions']
)
df['Month_Factor']=[
    monthly_factors[channel][month-1]
    for channel , month in zip( 
        df['Channel'],
        df['Date'].dt.month
    )]

df['Weekday_Factor']=(
    df['Date'].dt.day_of_week.map(weekday_factors))

sigma=0.15
df["Activity_Noise"] = rng.lognormal(
    mean=-0.5 * sigma**2,
    sigma=sigma,
    size=len(df)
)
df["Expected_Impressions"] = (
    df["Base_Impressions"]
    * df["Campaign_Strength"]
    * df["Month_Factor"]
    * df["Weekday_Factor"]
    * df["Activity_Noise"]
)

df["Impressions"] = rng.poisson(
    df["Expected_Impressions"].to_numpy()
)
df['Ad_Set']= pd.NA
monthly_totals = (
    df.assign(Month=df["Date"].dt.to_period("M"))
    .groupby(["Month", "Channel"])["Impressions"]
    .sum()
    .unstack("Channel")
)


sigma = 0.10
df['Price Noise'] =  rng.lognormal(
    mean=-0.5 * sigma **2,
    sigma=sigma,
    size= len(df)
    )



df["assumed_ctr"] = df['Channel'].map(lambda channel :channel_perm[channel]['ctr'])*df['Data_Source'].map(source_ctr_multi)
df["assumed_cvr"] = df['Channel'].map(lambda channel:channel_perm[channel]['conversion_rate'] )* df['Data_Source'].map(source_cvr_multi)* df['Campaign_ID'].map(campaign_cvr_multi)


for column in ["assumed_ctr", "assumed_cvr"]:
    assert df[column].notna().all()
    assert df[column].between(0,1).all()

df['Clicks'] = rng.binomial(n = df['Impressions'].to_numpy(),p = df["assumed_ctr"].to_numpy()) 
df['Conversions']= rng.binomial(n = df['Clicks'].to_numpy(),p=df["assumed_cvr"].to_numpy())
df["Spend"] = 0.0

for channel, assumptions in channel_perm.items():
    mask = df["Channel"].eq(channel)

    if "cpm" in assumptions:
        df.loc[mask, "Spend"] = (
            df.loc[mask, "Impressions"]
            / 1000
            * assumptions["cpm"]
            *df.loc[mask,"Price Noise"]
        )

    elif "cpc" in assumptions:
        df.loc[mask, "Spend"] = (
            df.loc[mask, "Clicks"]
            * assumptions["cpc"]
            *df.loc[mask,"Price Noise"]

        )


df["Spend"] = df["Spend"].round(2)


video_probability = {
    "Programmatic": 0.105,
    "Paid Social": 0.12,
    "Paid Search": 0.00,
    "Organic": 0.06
}

video_opportunities = np.where(
    df["Channel"].eq("Organic"),
    df["Clicks"],
    df["Impressions"]
)

probabilities = df["Channel"].map(video_probability)

assert probabilities.notna().all()
assert probabilities.between(0, 1).all()

df["Video_Views"] = rng.binomial(
    n=video_opportunities,
    p=probabilities.to_numpy()
)

assert (df["Video_Views"] >= 0).all()
assert (df["Video_Views"] <= video_opportunities).all()

reporting_col = ['Date','Campaign_ID','Campaign_Name','Data_Source','Channel','Ad_Set','Impressions','Clicks','Conversions','Spend','Video_Views']
df[reporting_col].to_csv(
    'marketing_data(with_name).csv',
    index=False,
    date_format='%Y-%m-%d'
)