# Apple App Store Review Analyze API

This project provides a REST API to collect, process, and analyze user reviews for any app from the Apple App Store. The system calculates key metrics, performs sentiment analysis, and identifies common issues to provide actionable insights.

## Key Features

* **Data Collection**: Gathers up to 100 random reviews for a specified app.
* **Text Processing**: Cleans and prepares text data for analysis.
* **Metrics Calculation**: Computes the average rating and the distribution of scores.
* **NLP Insights**:
  * **Sentiment Analyze**: Classifies reviews as positive, negative, or neutral.
  * **Keyword Detection**: Finds the most frequent terms in negative reviews.
  * **Actionable Advice**: Formulates recommendations based on the analysis.
* **Visualization**: Creates charts for rating and sentiment distribution.
* **REST API**: Provides simple endpoints to access the functionality.

## Deployment and Running Instructions

### 1. Prerequisites

* Python 3.8+
* `pip` for package management

### 2. Installation

1. **Clone the repository:**
   ```bash
   git clone <your-repository-url>
   cd <folder-name>
   ```

2. **Create and activate a virtual environment (recommended):**
   ```bash
   python -m venv venv
   source venv/bin/activate  # For Windows: venv\Scripts\activate
   ```

3. **Install the required dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
   *On the first run, the script will automatically download the necessary models for NLTK.*

### 3. Running the API

To start the local development server, run the command:
```bash
flask run --port 5001
```
The server will be available at `http://127.0.0.1:5001`.

## API Usage

### Main Endpoint: `POST /analyze`

This endpoint triggers a full analysis for the specified application.

* **URL**: `/analyze`
* **Method**: `POST`
* **Request Body** (JSON):
  ```json
  {
    "app_name": "app-name",
    "app_id": "app-id",
    "country": "country-code"
  }
  ```
  * `app_name` (string, required): The name of the app (used for naming files).
  * `app_id` (string, required): The app's ID in the App Store.
  * `country` (string, optional): A two-letter country code (e.g., `us`, `gb`, `ua`). Defaults to `ua`.

#### Example Request (using `curl`):
```bash
curl -X POST [http://127.0.0.1:5001/analyze](http://127.0.0.1:5001/analyze) \
-H "Content-Type: application/json" \
-d '{
    "app_name": "monobank",
    "app_id": "1282375231",
    "country": "ua"
}'
```

#### Example of a Successful Response (JSON):
```json
{
  "app_info": {
    "app_name": "monobank",
    "app_id": "1282375231",
    "country": "ua",
    "total_reviews_analyzed": 100
  },
  "metrics": {
    "average_rating": 4.85,
    "rating_distribution_percent": {
      "1": "3.0%",
      "2": "1.0%",
      "3": "2.0%",
      "4": "5.0%",
      "5": "89.0%"
    },
    "sentiment_distribution_percent": {
      "positive": "90.0%",
      "negative": "8.0%",
      "neutral": "2.0%"
    }
  },
  "insights": {
    "actionable_insights": [
      "Users often complain about issues related to: 'commission, support, update, transfer, limit'. It is recommended to pay attention to these aspects for improvement."
    ],
    "common_keywords_in_negative_reviews": {
      "commission": 5,
      "support": 4,
      "update": 3,
      "transfer": 3,
      "limit": 2
    }
  },
  "links": {
    "visualizations": {
      "rating_distribution_plot": "/download/monobank_rating_distribution.png",
      "sentiment_distribution_plot": "/download/monobank_sentiment_distribution.png"
    },
    "raw_data_csv": "/download/monobank_reviews.csv"
  }
}
```

### Endpoint for File Downloads: `GET /download/<filename>`

Allows downloading the generated files (charts and CSV with reviews).

* **URL**: `/download/<filename>`
* **Method**: `GET`

#### Example Request (in a browser or `curl`):
```bash
# Open in browser
[http://127.0.0.1:5001/download/monobank_rating_distribution.png](http://127.0.0.1:5001/download/monobank_rating_distribution.png)
```

## Approach and Key Decisions

* **Technology Stack**:
  * **Flask**: A lightweight web framework, ideal for creating a REST API.
  * **Pandas**: For convenient data manipulation and analysis.
  * **app-store-reviews-reader**: A library for fetching reviews without complex web scraping.
  * **NLTK (VADER)**: Used for sentiment analysis. VADER is well-suited for short texts like reviews and does not require pre-training.
  * **Matplotlib/Seaborn**: For creating high-quality visualizations.
* **Project Structure**: The analysis logic is separated into its own module (`analysis_pipeline.py`), which makes the code cleaner and easier to test and maintain. The main `app.py` file is only responsible for API routing.
* **Error Handling**: The API includes basic error handling, such as when reviews cannot be fetched or when required fields are missing from a request.

### Sample Report for the "TikTok" App (ID: 835599320)

*This report was generated based on 100 random reviews from the App Store (US region).*

#### Key Metrics:

* **Average Rating**: **4.62 / 5**
* **Rating Distribution**:
  * ⭐️⭐️⭐️⭐️⭐️: 78%
  * ⭐️⭐️⭐️⭐️: 11%
  * ⭐️⭐️⭐️: 4%
  * ⭐️⭐️: 2%
  * ⭐️: 5%
* **Sentiment Analyze**:
  * 😊 Positive: 81%
  * 😐 Neutral: 5%
  * 😞 Negative: 14%

#### Visualizations:

* **Rating Distribution:**
* **Sentiment Distribution:**

#### Key Insights and Recommendations:

1. **Overall Picture**: The app has a high average rating and predominantly positive reviews, indicating high user satisfaction.
2. **Problem Areas (based on negative reviews)**:
   * **Keywords**: `ads`, `glitch`, `update`, `videos`, `sound`.
   * **Recommendation**: Users frequently complain about the number of **ads** and **technical glitches** after recent **updates**. It's worth checking the app's stability and considering ways to make ads less intrusive. There are also complaints about **sound** issues in some videos.
3. **Actionable Steps**:
   * Conduct A/B testing of different ad formats to find the least annoying option.
   * Strengthen QA testing before releasing new updates, paying special attention to stability and core features (video playback, sound).
