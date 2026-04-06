import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sqlalchemy import create_engine

# Database Connection
def connect_db():
    return create_engine('postgresql://postgres:gatling345ogrut@localhost:5432/youtube_dw')

def sentiment_analysis():
    engine = connect_db()
    query = """
    SELECT 
        vd.title as video_title,
        AVG(ft.sentiment_score) as avg_sentiment,
        COUNT(*) as comment_count,
        SUM(CASE WHEN ft.sentiment = 'positive' THEN 1 ELSE 0 END) as positive_count,
        SUM(CASE WHEN ft.sentiment = 'negative' THEN 1 ELSE 0 END) as negative_count
    FROM fact_table ft
    JOIN video_details_dim vd ON ft.video_id = vd.video_id
    GROUP BY vd.title
    ORDER BY avg_sentiment DESC
    """
    df = pd.read_sql(query, engine)
    
    plt.figure(figsize=(12, 25))
    sns.barplot(data=df, x='avg_sentiment', y='video_title', palette='RdYlGn')
    plt.title('Sentiment Analysis by Video')
    plt.xlabel('Average Sentiment Score (-1 to 1)')
    plt.ylabel('')
    plt.tight_layout()
    plt.savefig('sentiment_analysis_by_video.png', dpi=300)
    plt.close()
    
    print("Top 3 Most Positive Videos:")
    print(df.head(10))
    print("\nTop 3 Most Negative Videos:")
    print(df.tail(10))

if __name__ == "__main__":
    sentiment_analysis()