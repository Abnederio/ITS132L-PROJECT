import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sqlalchemy import create_engine

def connect_db():
    return create_engine('postgresql://postgres:gatling345ogrut@localhost:5432/youtube_dw')

def engagement_analysis():
    engine = connect_db()
    query = """
    SELECT 
        vd.title,
        vd.view_count,
        vd.like_count,
        COUNT(ft.comment_id) as comment_count
    FROM video_details_dim vd
    JOIN fact_table ft ON vd.video_id = ft.video_id
    GROUP BY vd.title, vd.view_count, vd.like_count
    """
    df = pd.read_sql(query, engine)
    
    # Calculate ratios
    df['comment_ratio'] = df['comment_count'] / df['view_count']
    df['like_ratio'] = df['like_count'] / df['view_count']
    
    plt.figure(figsize=(12, 6))
    plt.subplot(1, 2, 1)
    sns.scatterplot(data=df, x='view_count', y='comment_ratio')
    plt.xscale('log')
    plt.title('Comment Engagement')
    
    plt.subplot(1, 2, 2)
    sns.scatterplot(data=df, x='view_count', y='like_ratio')
    plt.xscale('log')
    plt.title('Like Engagement')
    
    plt.tight_layout()
    plt.savefig('engagement_analysis.png', dpi=300)
    plt.close()
    
    print("\nEngagement Statistics:")
    print(df[['view_count', 'comment_ratio', 'like_ratio']].describe())

if __name__ == "__main__":
    engagement_analysis()