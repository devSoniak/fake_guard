import os
import requests
from dotenv import load_dotenv

load_dotenv()

NEWSDATA_API_KEY = os.getenv("NEWSDATA_API_KEY")
X_BEARER_TOKEN = os.getenv("X_BEARER_TOKEN")

def fetch_news(query):
    """
    Fetches real news articles from NewsData.io API using the query.
    """
    if not NEWSDATA_API_KEY:
        print("Error: NEWSDATA_API_KEY not found.")
        return []

    url = "https://newsdata.io/api/1/latest"
    params = {
        "apikey": NEWSDATA_API_KEY,
        "q": query,
        "language": "en",
        "size": 5  # Limit to 5 for now to be safe
    }
    
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        
        articles = []
        if "results" in data:
            for item in data["results"]:
                articles.append({
                    "title": item.get("title"),
                    "description": item.get("description"),
                    "source": item.get("source_id"), # or source_name if available
                    "link": item.get("link"),
                    "pubDate": item.get("pubDate")
                })
        return articles
            
    except Exception as e:
        print(f"Error fetching news: {e}")
        return []

def fetch_tweets(query):
    """
    Fetches recent tweets related to the query using X API v2.
    """
    if not X_BEARER_TOKEN:
        print("Error: X_BEARER_TOKEN not found.")
        return []

    search_url = "https://api.x.com/2/tweets/search/recent"
    headers = {
        "Authorization": f"Bearer {X_BEARER_TOKEN}",
        "User-Agent": "v2RecentSearchPython"
    }
    # Enhance query to filter retweets and language
    # Twitter query length is limited, so we might need to truncate the query if it's too long
    # Usually max 512 chars for Standard, but query param is shorter.
    # Let's keep it simple.
    
    final_query = f"{query} -is:retweet lang:en"
    
    params = {
        "query": final_query,
        "max_results": 10,
        "tweet.fields": "created_at,author_id,text,source"
    }

    try:
        response = requests.get(search_url, headers=headers, params=params)
        
        if response.status_code != 200:
            print(f"Error fetching tweets: {response.status_code} {response.text}")
            return []
            
        json_response = response.json()
        tweets = []
        
        if "data" in json_response:
            for tweet in json_response["data"]:
                tweets.append({
                    "text": tweet.get("text"),
                    "author_id": tweet.get("author_id"),
                    "created_at": tweet.get("created_at"),
                    "id": tweet.get("id")
                })
        return tweets

    except Exception as e:
        print(f"Error fetching tweets: {e}")
        return []
