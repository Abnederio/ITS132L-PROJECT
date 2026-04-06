import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sqlalchemy import create_engine
from matplotlib.dates import DateFormatter

def connect_db():
    return create_engine('postgresql://postgres:gatling345ogrut@localhost:5432/youtube_dw')

def temporal_analysis():
    engine = connect_db()
    query = """
    SELECT 
        (dd.year || '-' || dd.month || '-' || dd.day)::date as upload_date,
        AVG(ft.sentiment_score) as avg_sentiment,
        COUNT(*) as comment_count
    FROM fact_table ft
    JOIN video_details_dim vd ON ft.video_id = vd.video_id
    JOIN date_dim dd ON vd.date_id = dd.date_id
    GROUP BY upload_date
    ORDER BY upload_date
    """
    df = pd.read_sql(query, engine)
    
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10))
    
    # Sentiment over time
    ax1.plot(df['upload_date'], df['avg_sentiment'], marker='o')
    ax1.set_title('Sentiment Trend Over Time')
    ax1.xaxis.set_major_formatter(DateFormatter("%Y-%m"))
    
    # Comment volume over time
    ax2.bar(df['upload_date'], df['comment_count'])
    ax2.set_title('Comment Volume Over Time')
    ax2.xaxis.set_major_formatter(DateFormatter("%Y-%m"))
    
    plt.tight_layout()
    plt.savefig('temporal_trends.png', dpi=300)
    plt.close()
    
    print("\nTemporal Trends:")
    print(df.describe())

if __name__ == "__main__":
    temporal_analysis()