from flask import Flask, request, jsonify
from flask_cors import CORS
from analyzer import extract_keywords, analyze_claim # Added extract_keywords
from news_fetcher import fetch_news, fetch_tweets

app = Flask(__name__, static_url_path='', static_folder='static')
CORS(app)

@app.route('/')
def home():
    return app.send_static_file('index.html')

@app.route('/api/verify', methods=['POST'])
def verify_claim():
    try:
        data = request.json
        if not data or 'text' not in data:
            return jsonify({'error': 'No text provided'}), 400
        
        claim_text = data['text']
        
        # 1. Extract keywords for better search results
        print(f"Extracting keywords for claim: {claim_text[:50]}...")
        search_query = extract_keywords(claim_text)
        print(f"Using search query: {search_query}")
        
        # 2. Fetch external data
        print("Fetching news...")
        news_articles = fetch_news(search_query)
        print(f"Found {len(news_articles)} news articles.")
        
        print("Fetching tweets...")
        tweets = fetch_tweets(search_query) 
        print(f"Found {len(tweets)} tweets.")
        
        # 3. Analyze with AI
        print("Analyzing claim...")
        analysis_result = analyze_claim(claim_text, news_articles, tweets)
        
        # 4. Construct response
        response = {
            "verdict": analysis_result.get("verdict", "UNVERIFIED"),
            "confidence": analysis_result.get("confidence", 0),
            "summary": analysis_result.get("summary", ""),
            "detailed_analysis": analysis_result.get("detailed_analysis", ""),
            "red_flags": analysis_result.get("red_flags", []),
            "indicators": analysis_result.get("indicators", {}),
            "advice": analysis_result.get("advice", ""),
            "related_news": news_articles,
            "tweets_analyzed": len(tweets)
        }
        
        return jsonify(response)
        
    except Exception as e:
        print(f"Error processing request: {e}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
