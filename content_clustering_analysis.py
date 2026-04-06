import pandas as pd
import matplotlib.pyplot as plt
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans
import numpy as np
from sqlalchemy import create_engine

def connect_db():
    return create_engine('postgresql://postgres:gatling345ogrut@localhost:5432/youtube_dw')

def content_clustering():
    engine = connect_db()
    query = "SELECT title FROM video_details_dim"
    df = pd.read_sql(query, engine)
    
    # Cluster videos by title keywords into 4 groups
    tfidf = TfidfVectorizer(stop_words='english', max_features=50)
    title_vectors = tfidf.fit_transform(df['title'])
    kmeans = KMeans(n_clusters=4, random_state=42).fit(title_vectors)
    
    # Get top keywords per cluster
    feature_names = tfidf.get_feature_names_out()
    cluster_keywords = []
    cluster_counts = []
    
    for i in range(4):
        # Get the indices of the top 3 words for this cluster
        top_word_indices = np.argsort(kmeans.cluster_centers_[i])[-3:]
        # Convert indices to actual words
        top_words = [str(feature_names[idx]) for idx in top_word_indices[::-1]]  # Reverse to get descending order
        cluster_keywords.append(f"Cluster {i+1}: {', '.join(top_words)}")
        cluster_counts.append(np.sum(kmeans.labels_ == i))
    
    plt.figure(figsize=(10, 6))
    plt.barh(cluster_keywords, cluster_counts)
    plt.title('Video Content Clusters (4 Groups)')
    plt.xlabel('Number of Videos')
    plt.tight_layout()
    plt.savefig('content_clusters.png', dpi=300)
    plt.show()
    
    print("\nContent Clusters Identified:")
    for i, (keywords, count) in enumerate(zip(cluster_keywords, cluster_counts)):
        print(f"{keywords} - {count} videos")
    
    # Add cluster labels to dataframe for inspection
    df['cluster'] = kmeans.labels_ + 1  # Make clusters 1-based for readability
    
    # Print sample titles from each cluster
    print("\nSample Videos from Each Cluster:")
    for cluster_num in range(1, 5):
        cluster_titles = df[df['cluster'] == cluster_num]['title']
        print(f"\nCluster {cluster_num} Examples:")
        print(cluster_titles.head(3).to_string(index=False))

if __name__ == "__main__":
    content_clustering()