import pandas as pd
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
import re
from tqdm import tqdm
tqdm.pandas()

# Initialize and extend VADER
analyzer = SentimentIntensityAnalyzer()

# Extended lexicon with custom weights
EXTENDED_LEXICON = {
    # Hate/offensive language
    'racist': -0.9, 'bigot': -0.8, 'slur': -0.7, 'nazi': -0.95, 'supremacist': -0.85,
    'trash': -0.7, 'garbage': -0.7, 'kill yourself': -1.0, 'die': -0.8,
    'kys': -1.0, 'moron': -0.6, 'retard': -0.95, 'idiot': -0.7, 'dumbass': -0.75,
    'bastard': -0.6, 'fascist': -0.9, 'pedo': -0.85, 'degenerate': -0.6,
    'rot': -0.8, 'rotting': -0.85, 'prison': -0.6, 'jail': -0.7, 'deserve': -0.5, 
    'hope': -0.3, 'filth': -0.8, 'filthy': -0.8, 'asshole': -0.7, 'arrested': -0.6,

    # Laughter/Humor
    'lol': 0.3, 'lmao': 0.5, 'lmfao': 0.6, 'rofl': 0.4, 'haha': 0.2, 
    'hehe': 0.2, 'xd': 0.3, '😂': 0.5, '🤣': 0.6, 'ahaha': 0.3, 'ahahaha': 0.3,

    # Negative imperatives
    'go back': -0.7, 'leave now': -0.6, 'stop posting': -0.5,
    'shut up': -0.8, 'get lost': -0.6, 'nooo': -0.4,

    # Sarcasm indicators
    'sure': -0.3, 'whatever': -0.4, 'nice...': -0.5, 'great...': -0.6,
    'amazing...': -0.6, 'wow...': -0.5, 'please...': -0.3,
    
    # Contextual words
    'fun': 0.1,  # Normally positive, but overridden in negative contexts
    'happy': 0.6, 'glad': 0.5  # Positive but need context checking
}

# Custom phrase patterns that should always be negative
HOSTILE_PHRASES = {
    r'go back (to )?jail': -0.9,
    r'leave youtube': -0.7,
    r'should be banned': -0.8,
    r'stop (posting|uploading)': -0.6,
    r'nooo\s+': -0.5,
    r'back jail': -0.8,
    r'rot(ting)? (in )?(prison|jail)': -0.9,
    r'deserve (to )?(rot|die)': -0.9,
    r'hope (they|you|he|she) (rot|die)': -0.8,
    r'fun (rot|die|prison|jail)': -0.7,
    r'filthy? \w+': -0.7,
    r'(happy|glad) (.*) (arrested|prison|jail|die|rot)': -0.7,
    r'asshole (.*) (haha+|😂|🤣)': -0.8
}

analyzer.lexicon.update(EXTENDED_LEXICON)

def analyze_sentiment(text):
    """Enhanced sentiment analysis with sarcasm and context detection"""
    text = str(text).lower().strip()
    
    # First check for hostile phrases (override everything else)
    for pattern, score in HOSTILE_PHRASES.items():
        if re.search(pattern, text):
            return 'negative', score
    
    # Special cases
    if ('happy' in text or 'glad' in text) and any(neg in text for neg in ['arrested', 'prison', 'jail', 'die', 'rot']):
        return 'negative', -0.7
    if 'fun' in text and any(neg in text for neg in ['rot', 'die', 'prison', 'jail', 'filth']):
        return 'negative', -0.7
    
    # Analyze with VADER
    scores = analyzer.polarity_scores(text)
    compound = scores['compound']
    
    # Special handling for laughter in negative contexts
    negative_terms = ['jail', 'prison', 'rot', 'die', 'deserve', 'filth', 'filthy', 'arrested', 'asshole']
    has_negative = any(term in text for term in negative_terms)
    laughter_terms = ['lol','lmao','lmfao','😂','🤣','haha','ahaha','ahahaha']
    has_laughter = any(term in text for term in laughter_terms)
    
    if has_negative and has_laughter:
        laughter_impact = 0.1 * sum(1 for term in laughter_terms if term in text)
        compound = max(compound - 0.4, -0.9)  # Strong penalty for negative laughter
    else:
        laugh_boost = sum(EXTENDED_LEXICON.get(term, 0) for term in laughter_terms 
                         if term in text) * 0.2
        laughter_impact = min(laugh_boost, 0.3)
    
    # Context handling for "but" constructions
    if 'but' in text:
        parts = text.split('but')
        if len(parts) > 1:
            latter_score = analyzer.polarity_scores(parts[-1])['compound']
            compound = compound * 0.5 + latter_score * 0.5
    
    # Sarcasm/pleading detection
    if any(word in text for word in ['nooo', 'pls', 'begging', 'please...']):
        compound -= 0.3
    
    final_score = min(max(compound + laughter_impact, -1), 1)
    
    # Consolidated classification
    if final_score >= 0.15:
        return 'positive', final_score
    elif final_score <= -0.15 or any(term in text for term in [k for k,v in EXTENDED_LEXICON.items() if v <= -0.7]):
        return 'negative', final_score
    else:
        return 'neutral', final_score

# Load and process data
df = pd.read_csv('fact_table.csv')
print("Analyzing sentiments with combined negative/hate category...")

df[['sentiment', 'sentiment_score']] = df['comment'].progress_apply(
    lambda x: pd.Series(analyze_sentiment(x))
)

# Save results
output_cols = [
    'comment_id', 'video_id', 'author_name', 'like_count', 'date_id',
    'comment', 'has_url', 'sentiment', 'sentiment_score'
]
df[output_cols].to_csv('fact_table_with_sentiment.csv', index=False)

# Analysis summary
print(f"""
Sentiment Analysis Complete
===========================
Total comments: {len(df)}
Positive: {len(df[df.sentiment == 'positive']):,} 
Negative: {len(df[df.sentiment == 'negative']):,} 
Neutral: {len(df[df.sentiment == 'neutral']):,}

Average Scores:
Positive: {df[df.sentiment == 'positive'].sentiment_score.mean():.2f}
Negative: {df[df.sentiment == 'negative'].sentiment_score.mean():.2f}
""")


