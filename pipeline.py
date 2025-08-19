import os
import pandas as pd
import re
import nltk
from app_store.app_store_reviews_reader import AppStoreReviewsReader
from nltk.sentiment.vader import SentimentIntensityAnalyzer
from nltk.corpus import stopwords
from collections import Counter
import matplotlib.pyplot as plt
import seaborn as sns
import logging

# Check and load the necessary NLTK resources (only on first run)
try:
    nltk.data.find('sentiment/vader_lexicon.zip')
    nltk.data.find('corpora/stopwords.zip')
    logging.info("NLTK resources (vader_lexicon, stopwords) already loaded.")
except LookupError:
    logging.info("No NLTK resources found. Loading...")
    nltk.download('vader_lexicon', quiet=True)
    nltk.download('stopwords', quiet=True)
    logging.info("NLTK resources successfully loaded.")


# --- Text processing functions ---

def clean_text(text):
    """Cleans text of special characters, links, and converts to lowercase."""
    if not isinstance(text, str):
        return ""
    text = text.lower()
    text = re.sub(r'http\S+', '', text)  # Removing URL
    text = re.sub(r'[^a-zа-яїієґ\s]', '', text)  # Removing non-letter characters
    text = re.sub(r'\s+', ' ', text).strip()  # Removing extra spaces
    return text


def get_keywords(texts, top_n=20):
    """Identifies the most common keywords, excluding stop words."""
    # Extended list of stop words (English + Ukrainian)
    stop_words = set(stopwords.words('english')).union(set(stopwords.words('russian')))  # NLTK does not have Ukrainian
    uk_stopwords = {'і', 'в', 'та', 'на', 'з', 'до', 'не', 'що', 'це', 'але', 'як', 'у', 'по', 'для', 'за', 'про',
                    'все', 'дуже'}
    stop_words.update(uk_stopwords)

    all_words = " ".join(texts).split()
    filtered_words = [word for word in all_words if word not in stop_words and len(word) > 2]
    return Counter(filtered_words).most_common(top_n)


# --- Functions for analysis ---

def analyze_sentiment(text):
    """Analyzes the tone of the text using VADER."""
    sia = SentimentIntensityAnalyzer()
    sentiment_score = sia.polarity_scores(text)

    if sentiment_score['compound'] >= 0.05:
        return 'positive'
    elif sentiment_score['compound'] <= -0.05:
        return 'negative'
    else:
        return 'neutral'


# --- Visualization functions ---

def create_visualizations(df, app_name):
    """Creates and saves plots of rating and tone distribution."""
    output_dir = 'output'
    paths = {}

    # Plot styles
    sns.set_theme(style="whitegrid")

    # 1. Rating distributions
    plt.figure(figsize=(10, 6))
    sns.countplot(x='rating', data=df, palette='viridis', order=df['rating'].value_counts().index, hue='rating', legend=False)
    plt.title(f'Rating distribution for "{app_name}"', fontsize=16)
    plt.xlabel('Rating (number of stars)', fontsize=12)
    plt.ylabel('Reviews quantity', fontsize=12)
    rating_dist_path = os.path.join(output_dir, f'{app_name}_rating_distribution.png')
    plt.savefig(rating_dist_path)
    plt.close()
    paths['rating_distribution_plot'] = f"/download/{os.path.basename(rating_dist_path)}"

    # 2. Tonality distributions
    plt.figure(figsize=(10, 6))
    sns.countplot(x='sentiment', data=df, palette='magma', order=['positive', 'neutral', 'negative'], hue='sentiment', legend=False)
    plt.title(f'Distribution of tone of responses for"{app_name}"', fontsize=16)
    plt.xlabel('Tonality', fontsize=12)
    plt.ylabel('Reviews quantity', fontsize=12)
    sentiment_dist_path = os.path.join(output_dir, f'{app_name}_sentiment_distribution.png')
    plt.savefig(sentiment_dist_path)
    plt.close()
    paths['sentiment_distribution_plot'] = f"/download/{os.path.basename(sentiment_dist_path)}"

    return paths


# --- Main function ---

def run_full_analyzes(app_name, app_id, country='ua', review_count=100):
    """
    Main function for running the full analysis pipeline.
    """
    # 1. Data collection
    logging.info(f"Collection of {review_count} reviews for {app_name} (ID: {app_id}) in the country {country}...")

    try:
        # Initialize the scraper with the application ID and country
        scraper = AppStoreReviewsReader(country=country, app_id=app_id)
        # Reviews collection
        reviews = scraper.fetch_reviews()
        reviews = reviews[:review_count]

    except Exception as e:
        logging.error(f"Error while collecting feedback: {e}", exc_info=True)
        raise ValueError(
            "Unable to collect reviews. "
            "Check the application ID, availability in the specified country, "
            "or try again later."
        )

    if not reviews:
        raise ValueError(f"No reviews found for the application '{app_name}' in country '{country}'.")


    df = pd.DataFrame(reviews)
    logging.info(f"Collected {len(df)} reviews.")

    # 2. Data processing
    logging.info("Data processing...")
    df = df[['date', 'content', 'rating', 'title', 'author_name']]
    df['cleaned_review'] = df['content'].apply(clean_text)

    # 3. Tonality analyzes (NLP)
    logging.info("Tonality analyzes...")
    df['sentiment'] = df['cleaned_review'].apply(analyze_sentiment)

    # 4. Metric calculation
    logging.info("Metric calculation...")
    average_rating = round(df['rating'].mean(), 2)
    rating_distribution = df['rating'].value_counts(normalize=True).sort_index().apply(lambda x: f"{x:.1%}").to_dict()
    sentiment_distribution = df['sentiment'].value_counts(normalize=True).apply(lambda x: f"{x:.1%}").to_dict()

    # 5. Keywords from negative reviews
    logging.info("Search for keywords in negative reviews...")
    negative_reviews_text = df[df['sentiment'] == 'negative']['cleaned_review']
    common_keywords_in_negative = get_keywords(negative_reviews_text)

    # 6. Insight generation
    actionable_insights = []
    if common_keywords_in_negative:
        keywords_str = ", ".join([word for word, count in common_keywords_in_negative[:5]])
        actionable_insights.append(
            f"The users often complain about problems related to: '{keywords_str}'. "
            "It is recommended to pay attention to these aspects for improvement."
        )
    if average_rating < 3.5:
        actionable_insights.append(
            f"The average rating ({average_rating}) is quite low. "
            "It is worth analyzing negative reviews to identify the main reasons for dissatisfaction."
        )
    if sentiment_distribution.get('negative', '0%').strip('%') > '25':
        actionable_insights.append(
            "A high proportion of negative reviews. This may indicate serious problems with the app."
        )

    # 7. Visualization
    logging.info("Creating visualizations...")
    plot_paths = create_visualizations(df, app_name.replace(" ", "_"))

    # 8. Store raw data
    raw_data_path = os.path.join('output', f'{app_name.replace(" ", "_")}_reviews.csv')
    df.to_csv(raw_data_path, index=False, encoding='utf-8-sig')

    # final output
    result = {
        "app_info": {
            "app_name": app_name,
            "app_id": app_id,
            "country": country,
            "total_reviews_analyzed": len(df)
        },
        "metrics": {
            "average_rating": average_rating,
            "rating_distribution_percent": rating_distribution,
            "sentiment_distribution_percent": sentiment_distribution
        },
        "insights": {
            "actionable_insights": actionable_insights if actionable_insights else [
                "Overall, the reviews are positive, no significant problems were identified."],
            "common_keywords_in_negative_reviews": dict(common_keywords_in_negative)
        },
        "links": {
            "visualizations": plot_paths,
            "raw_data_csv": f"/download/{os.path.basename(raw_data_path)}"
        }
    }

    return result
