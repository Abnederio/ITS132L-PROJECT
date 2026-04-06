import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sqlalchemy import create_engine

def connect_db():
    return create_engine('postgresql://postgres:gatling345ogrut@localhost:5432/youtube_dw')

def volatility_analysis():
    engine = connect_db()
    query = """
    SELECT 
        vd.title,
        STDDEV(ft.sentiment_score) as sentiment_volatility,
        COUNT(*) as comment_count
    FROM fact_table ft
    JOIN video_details_dim vd ON ft.video_id = vd.video_id
    GROUP BY vd.title
    HAVING COUNT(*) > 10
    """
    df = pd.read_sql(query, engine)
    
    plt.figure(figsize=(12, 6))
    sns.scatterplot(data=df, x='sentiment_volatility', y='comment_count')
    plt.title('Comment Volume vs Sentiment Volatility')
    plt.xlabel('Sentiment Standard Deviation')
    plt.ylabel('Number of Comments')
    plt.tight_layout()
    plt.savefig('volatility_analysis.png', dpi=300)
    plt.close()
    
    print("\nVolatility Statistics:")
    print(df.describe())
    print("\nTop 3 Most Controversial Videos:")
    print(df.nlargest(3, 'sentiment_volatility'))

if __name__ == "__main__":
    volatility_analysis()