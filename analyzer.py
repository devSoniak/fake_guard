import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

client = OpenAI(
    api_key=GROQ_API_KEY,
    base_url="https://api.groq.com/openai/v1",
)

def extract_keywords(claim):
    """
    Extracts keywords from the claim to use for search queries.
    This is a simplified version using the LLM itself or basic NLP.
    For now, let's use the LLM to get the best search query.
    """
    system_prompt = "You are a search query generator. Given a claim, extract the most relevant keywords for a news search query. Return ONLY the keywords, separated by spaces."
    
    try:
        completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": claim}
            ],
            model="llama-3.3-70b-versatile"
        )
        return completion.choices[0].message.content.strip()
    except Exception:
        # Fallback: just use the first few words if LLM fails or for speed
        return " ".join(claim.split()[:5])

def analyze_claim(claim, news_articles, tweets):
    """
    Analyzes a claim using Groq API, leveraging fetched news and tweets.
    """
    
    # Construct the context from news and tweets
    news_context = "\n".join([f"- {article['title']}: {article.get('description', '')}" for article in news_articles])
    tweets_context = "\n".join([f"- {tweet['text']} (by {tweet['author_id']})" for tweet in tweets])
    
    system_prompt = """
    You are an expert fact-checker and fake news detection system. 
    Analyze the following claim based on the provided real news context and social media chatter.
    
    You must return a valid JSON object with the following structure:
    {
        "verdict": "REAL" | "FAKE" | "MISLEADING" | "UNVERIFIED",
        "confidence": <number between 0 and 100>,
        "summary": "<short summary of the analysis>",
        "detailed_analysis": "<detailed explanation>",
        "red_flags": ["<list of red flags if any>"],
        "indicators": {
            "<indicator_name>": "<description>"
        },
        "advice": "<advice for the user>"
    }
    """
    
    user_prompt = f"""
    Claim: "{claim}"
    
    Real News Context:
    {news_context if news_context else "No direct news articles found."}
    
    Social Media Context:
    {tweets_context if tweets_context else "No relevant tweets found."}
    
    Based on this information, verify the claim.
    """

    try:
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": system_prompt,
                },
                {
                    "role": "user",
                    "content": user_prompt,
                }
            ],
            model="llama-3.3-70b-versatile",
            response_format={"type": "json_object"},
        )
        
        result = chat_completion.choices[0].message.content
        return json.loads(result)
        
    except Exception as e:
        print(f"Error analyzing claim: {e}")
        return {
            "verdict": "ERROR",
            "confidence": 0,
            "summary": "An error occurred during analysis.",
            "detailed_analysis": str(e),
            "red_flags": [],
            "indicators": {},
            "advice": "Please try again later."
        }
