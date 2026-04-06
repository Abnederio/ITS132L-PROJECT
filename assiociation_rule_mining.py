import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sqlalchemy import create_engine
from mlxtend.frequent_patterns import apriori, association_rules
from mlxtend.preprocessing import TransactionEncoder

def connect_db():
    return create_engine('postgresql://postgres:gatling345ogrut@localhost:5432/youtube_dw')

def prepare_association_data():
    engine = connect_db()
    
    # Get median values for dynamic thresholds
    thresholds = pd.read_sql("""
        SELECT 
            PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY view_count) as median_views,
            PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY like_count::float/NULLIF(view_count,0)) as median_like_ratio,
            PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY comment_count) as median_comments
        FROM video_details_dim
    """, engine).iloc[0]
    
    # Dynamic threshold query
    query = f"""
    SELECT 
        vd.title,
        CASE WHEN vd.view_count > {thresholds['median_views']} THEN 'high_views' ELSE 'low_views' END as view_category,
        CASE WHEN AVG(ft.sentiment_score) > 0.1 THEN 'positive'
             WHEN AVG(ft.sentiment_score) < -0.1 THEN 'negative'
             ELSE 'neutral' END as sentiment_category,
        CASE WHEN COUNT(*) > {thresholds['median_comments']} THEN 'high_engagement' ELSE 'low_engagement' END as engagement,
        CASE WHEN vd.like_count::float / NULLIF(vd.view_count, 0) > {thresholds['median_like_ratio']} 
             THEN 'high_like_ratio' ELSE 'low_like_ratio' END as like_ratio,
        CASE WHEN vd.comment_count > {thresholds['median_comments']} THEN 'high_comments' ELSE 'low_comments' END as comment_level
    FROM fact_table ft
    JOIN video_details_dim vd ON ft.video_id = vd.video_id
    GROUP BY vd.title, vd.view_count, vd.like_count, vd.comment_count
    """
    
    df = pd.read_sql(query, engine)
    return df

def find_video_rules():
    df = prepare_association_data()
    
    # Create transactions with balanced features
    transactions = []
    for _, row in df.iterrows():
        items = [
            f"views_{row['view_category']}",
            f"sentiment_{row['sentiment_category']}",
            f"engagement_{row['engagement']}",
            f"like_ratio_{row['like_ratio']}",
            f"comments_{row['comment_level']}"
        ]
        transactions.append(items)
    
    # Check feature balance
    print("\nAdjusted Feature Distribution:")
    all_items = [item for sublist in transactions for item in sublist]
    print(pd.Series(all_items).value_counts())

    # Rule mining with relaxed parameters
    te = TransactionEncoder()
    te_ary = te.fit(transactions).transform(transactions)
    oht_df = pd.DataFrame(te_ary, columns=te.columns_)

    frequent_itemsets = apriori(oht_df, min_support=0.15, use_colnames=True, max_len=2)
    
    if not frequent_itemsets.empty:
        rules = association_rules(frequent_itemsets, metric="confidence", min_threshold=0.6)
        return rules[rules['lift'] > 1]
    return pd.DataFrame()

def visualize_rules(rules):
    if rules.empty:
        plt.figure(figsize=(10, 4))
        plt.text(0.5, 0.5, 
                'No Strong Rules Found\nTry:\n1. Lowering min_support to 0.05\n2. Reducing confidence to 0.4\n3. Adding title keywords as features', 
                ha='center', va='center', fontsize=12)
        plt.axis('off')
        plt.tight_layout()
        plt.savefig('association_rules.png', dpi=300)
        plt.close()
        return
    
    plt.figure(figsize=(12, 6))
    rules['rule'] = rules.apply(
        lambda x: f"{', '.join(list(x['antecedents']))} → {', '.join(list(x['consequents']))}", 
        axis=1
    )
    
    # Plot top 10 rules
    plot_rules = rules.head(10).sort_values('lift')
    
    sns.scatterplot(
        data=plot_rules,
        x='lift',
        y='rule',
        size='support',
        hue='confidence',
        sizes=(50, 200),
        palette='viridis'
    )
    
    plt.title("Top Association Rules for Video Engagement", pad=20)
    plt.xlabel("Lift (Strength of Association)")
    plt.ylabel("")
    plt.legend(bbox_to_anchor=(1.05, 1))
    plt.tight_layout()
    plt.savefig('association_rules.png', dpi=300, bbox_inches='tight')
    plt.show()

if __name__ == "__main__":
    print("Running Association Rule Mining (Excluding Categories)...")
    rules = find_video_rules()
    
    if not rules.empty:
        print("\nTop Association Rules:")
        print(rules[['antecedents', 'consequents', 'support', 'confidence', 'lift']].to_string(index=False))
        visualize_rules(rules)
    else:
        print("\nNo significant rules found with current settings.")
        visualize_rules(pd.DataFrame())
        
        # Data quality report
        engine = connect_db()
        data_stats = pd.read_sql("""
            SELECT 
                AVG(view_count) as avg_views,
                AVG(like_count) as avg_likes,
                AVG(comment_count) as avg_comments,
                AVG(like_count::float/NULLIF(view_count,0)) as avg_like_ratio,
                COUNT(DISTINCT title) as video_count
            FROM video_details_dim
        """, engine)
        print("\nData Statistics:")
        print(data_stats.to_string(index=False))
