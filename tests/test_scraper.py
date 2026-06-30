import pytest
from app.analyzer import OSINTAnalyzer
from app.scraper import RedditScraper

def test_sentiment_analysis():
    # Test positive text
    score, label = OSINTAnalyzer.analyze_sentiment("This is an amazing and great tool! Perfect performance.")
    assert score > 0
    assert label == "POSITIVE"

    # Test negative text
    score, label = OSINTAnalyzer.analyze_sentiment("Warning! Suspicious phishing scam and malicious threat detected.")
    assert score < 0
    assert label == "NEGATIVE"

    # Test neutral text
    score, label = OSINTAnalyzer.analyze_sentiment("Just typical content here. Running on local systems.")
    assert label == "NEUTRAL"

def test_regex_extraction():
    sample_text = (
        "Drop mail to analyst-lead@uaytech.com.tr. "
        "Also call +90-532-111-2233. "
        "Server IP is 10.0.0.1. "
        "Bitcoin ransom address is 1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa."
    )
    
    entities = OSINTAnalyzer.extract_entities(sample_text)
    
    types = [ent["type"] for ent in entities]
    values = [ent["value"] for ent in entities]
    
    assert "email" in types
    assert "analyst-lead@uaytech.com.tr" in values
    
    assert "phone" in types
    assert "ip_address" in types
    assert "10.0.0.1" in values
    
    assert "crypto_btc" in types
    assert "1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa" in values

def test_mock_scraper():
    scraper = RedditScraper()
    assert scraper.is_mock_mode() is True  # Should be True unless credentials are set in env
    
    # Test subreddit scrape mock generator
    mock_posts = scraper.scrape_subreddit("cybersecurity", limit=5)
    assert len(mock_posts) == 5
    assert mock_posts[0]["subreddit"] == "cybersecurity"
    assert "comments" in mock_posts[0]
    assert len(mock_posts[0]["comments"]) >= 2
    
    # Test user scrape mock data
    mock_user = scraper.scrape_user("dark_threat_actor")
    assert mock_user["username"] == "dark_threat_actor"
    assert "comment_karma" in mock_user
