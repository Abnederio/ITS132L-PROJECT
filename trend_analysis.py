# YouTube Sentiment Analysis: VitalyZD Arrest Impact
from sqlalchemy import create_engine
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from matplotlib.dates import DateFormatter
from datetime import datetime

def connect_db():
    return create_engine('postgresql://postgres:gatling345ogrut@localhost:5432/youtube_dw')

def fetch_data(engine):
    date_info = pd.read_sql("""
        SELECT 
            MIN(dd.year || '-' || dd.month || '-' || dd.day)::date as first_date,
            MAX(dd.year || '-' || dd.month || '-' || dd.day)::date as last_date
        FROM video_details_dim vd
        JOIN date_dim dd ON vd.date_id = dd.date_id
    """, engine)
    
    df = pd.read_sql("""
        SELECT 
            (dd.year || '-' || dd.month || '-' || dd.day)::date as full_date,
            AVG(ft.sentiment_score) as avg_sentiment,
            COUNT(*) as comment_count
        FROM fact_table ft
        JOIN date_dim dd ON ft.date_id = dd.date_id
        GROUP BY full_date
        ORDER BY full_date
    """, engine, parse_dates=['full_date'])
    
    return df, date_info.iloc[0,0], date_info.iloc[0,1]

def analyze_and_visualize(df, first_date, last_date, jail_date):
    plt.figure(figsize=(16,8))
    ax = plt.gca()
    
    sns.lineplot(data=df, x='full_date', y='avg_sentiment', 
                linewidth=2.5, color='#1f77b4', ax=ax, label='Daily Avg Sentiment')
    
    df['moving_avg'] = df['avg_sentiment'].rolling(7).mean()
    sns.lineplot(data=df, x='full_date', y='moving_avg', 
                linewidth=3, color='#ff7f0e', ax=ax, label='7-Day Moving Avg')
    
    plt.axvspan(first_date, jail_date, alpha=0.05, color='green', label='Pre-Arrest')
    plt.axvspan(jail_date, last_date, alpha=0.05, color="#595A02", label='Post-Arrest')
    plt.axvline(x=jail_date, color='black', linestyle='--', linewidth=2, label='Arrest Date')
    
    ax2 = ax.twinx()
    ax2.fill_between(df['full_date'], 0, df['comment_count'], 
                    alpha=0.2, color='grey', label='Comment Volume')
    ax2.set_ylabel('Daily Comment Count')
    
    ax.set_title(f'Trend Analysis: {first_date.strftime("%Y-%m-%d")} to {last_date.strftime("%Y-%m-%d")}\nArrest Date: {jail_date.strftime("%Y-%m-%d")}', pad=20)
    ax.set_xlabel('Date')
    ax.set_ylabel('Average Sentiment Score')
    ax.xaxis.set_major_formatter(DateFormatter("%Y-%m"))
    plt.grid(True, alpha=0.2)
    
    lines, labels = ax.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax.legend(lines + lines2, labels + labels2, loc='upper left')
    
    plt.tight_layout()
    plt.savefig('sentiment_analysis.png', dpi=300)
    plt.show()

def run_statistical_tests(df, jail_date):
    pre = df[df['full_date'] < jail_date]['avg_sentiment'].dropna()
    post = df[df['full_date'] >= jail_date]['avg_sentiment'].dropna()
    
    print("\n=== Statistical Results ===")
    print(f"Pre-Arrest Period: {pre.index.min().strftime('%Y-%m-%d')} to {pre.index.max().strftime('%Y-%m-%d')}")
    print(f"Post-Arrest Period: {post.index.min().strftime('%Y-%m-%d')} to {post.index.max().strftime('%Y-%m-%d')}")
    print(f"\nSample Sizes: Pre={len(pre)}, Post={len(post)}")
    print(f"Mean Sentiment: Pre={pre.mean():.3f}, Post={post.mean():.3f}")
    
    # Only run normality tests if we have enough data
    if len(pre) >= 3:
        _, pre_norm = stats.shapiro(pre)
        print(f"\nPre-Arrest Normality (Shapiro-Wilk): p={pre_norm:.4f}")
    else:
        print("\nPre-Arrest: Not enough data for normality test (need ≥3 points)")
    
    if len(post) >= 3:
        _, post_norm = stats.shapiro(post)
        print(f"Post-Arrest Normality (Shapiro-Wilk): p={post_norm:.4f}")
    else:
        print("Post-Arrest: Not enough data for normality test (need ≥3 points)")
    
    # Always show descriptive stats
    print("\n=== Descriptive Statistics ===")
    print("Pre-Arrest:")
    print(pre.describe())
    print("\nPost-Arrest:")
    print(post.describe())

if __name__ == "__main__":
    print("Running VitalyZD Arrest Impact Analysis...")
    engine = connect_db()
    
    print("\nFetching data from database...")
    df, first_date, last_date = fetch_data(engine)
    jail_date = pd.to_datetime('2025-06-11')
    
    print("\nDate Range:")
    print(f"First Video: {first_date.strftime('%Y-%m-%d')}")
    print(f"Last Comment: {last_date.strftime('%Y-%m-%d')}")
    print(f"Arrest Date: {jail_date.strftime('%Y-%m-%d')}")
    
    print("\nGenerating visualizations...")
    analyze_and_visualize(df, first_date, last_date, jail_date)
    
    print("\nRunning statistical tests...")
    run_statistical_tests(df, jail_date)
    
    print("\nAnalysis complete. Results saved to sentiment_analysis.png")