from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Dict, Any
import os
from datetime import datetime

from app.config import settings
from app.database import init_db, get_db, RedditPost, RedditComment, RedditUser, OSINTEntity
from app.scraper import RedditScraper
from app.analyzer import OSINTAnalyzer

app = FastAPI(
    title="Uaytech Reddit OSINT Scraper",
    description="OSINT data retrieval and analysis module for Reddit posts, comments, and user profiles.",
    version="1.0.0"
)

# Initialize database tables on startup
@app.on_event("startup")
def on_startup():
    init_db()

# Initialize Scraper
scraper = RedditScraper()

# API Endpoints

@app.post("/api/scrape/subreddit")
def scrape_subreddit(subreddit: str = Query(..., min_length=2), limit: int = Query(10, ge=1, le=50), db: Session = Depends(get_db)):
    """Triggers scraping of a subreddit and processes the data for OSINT indicators."""
    try:
        posts = scraper.scrape_subreddit(subreddit, limit)
        saved_count = 0
        entities_count = 0
        
        for post_data in posts:
            # Check if post already exists in DB
            db_post = db.query(RedditPost).filter(RedditPost.id == post_data["id"]).first()
            if db_post:
                continue # Skip duplicates
            
            # Analyze Post Sentiment
            combined_text = f"{post_data['title']} {post_data['selftext'] or ''}"
            post_score, post_label = OSINTAnalyzer.analyze_sentiment(combined_text)
            
            # Save Post
            new_post = RedditPost(
                id=post_data["id"],
                title=post_data["title"],
                author=post_data["author"],
                url=post_data["url"],
                selftext=post_data["selftext"],
                subreddit=post_data["subreddit"],
                score=post_data["score"],
                created_utc=post_data["created_utc"],
                sentiment_score=post_score,
                sentiment_label=post_label,
                num_comments=post_data["num_comments"]
            )
            db.add(new_post)
            saved_count += 1
            
            # Extract Entities from Post
            post_entities = OSINTAnalyzer.extract_entities(combined_text)
            for ent in post_entities:
                new_ent = OSINTEntity(
                    source_type="post",
                    source_id=post_data["id"],
                    entity_type=ent["type"],
                    entity_value=ent["value"],
                    context=ent["context"]
                )
                db.add(new_ent)
                entities_count += 1
            
            # Process Comments
            for comm in post_data["comments"]:
                comm_score, comm_label = OSINTAnalyzer.analyze_sentiment(comm["body"])
                new_comm = RedditComment(
                    id=comm["id"],
                    post_id=post_data["id"],
                    parent_id=comm["parent_id"],
                    author=comm["author"],
                    body=comm["body"],
                    score=comm["score"],
                    created_utc=comm["created_utc"],
                    sentiment_score=comm_score,
                    sentiment_label=comm_label
                )
                db.add(new_comm)
                
                # Extract Entities from Comment
                comm_entities = OSINTAnalyzer.extract_entities(comm["body"])
                for ent in comm_entities:
                    new_ent = OSINTEntity(
                        source_type="comment",
                        source_id=comm["id"],
                        entity_type=ent["type"],
                        entity_value=ent["value"],
                        context=ent["context"]
                    )
                    db.add(new_ent)
                    entities_count += 1
                    
        db.commit()
        return {
            "status": "success",
            "message": f"Successfully processed {len(posts)} posts from r/{subreddit}.",
            "new_posts_saved": saved_count,
            "osint_entities_extracted": entities_count,
            "mode": "MOCK" if scraper.is_mock_mode() else "REAL_API"
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/scrape/user")
def scrape_user(username: str = Query(...), db: Session = Depends(get_db)):
    """Triggers profiling of a specific Reddit user."""
    try:
        user_data = scraper.scrape_user(username)
        
        # Save to DB
        db_user = db.query(RedditUser).filter(RedditUser.username == username).first()
        if db_user:
            db_user.comment_karma = user_data["comment_karma"]
            db_user.link_karma = user_data["link_karma"]
            db_user.created_utc = user_data["created_utc"]
            db_user.is_gold = user_data["is_gold"]
            db_user.is_employee = user_data["is_employee"]
            db_user.fetched_at = datetime.utcnow()
        else:
            db_user = RedditUser(
                username=username,
                comment_karma=user_data["comment_karma"],
                link_karma=user_data["link_karma"],
                created_utc=user_data["created_utc"],
                is_gold=user_data["is_gold"],
                is_employee=user_data["is_employee"]
            )
            db.add(db_user)
            
        db.commit()
        return {
            "status": "success",
            "user": user_data,
            "mode": "MOCK" if scraper.is_mock_mode() else "REAL_API"
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/dashboard/stats")
def get_stats(db: Session = Depends(get_db)):
    """Returns database summary statistics for dashboard metrics."""
    total_posts = db.query(RedditPost).count()
    total_comments = db.query(RedditComment).count()
    total_users = db.query(RedditUser).count()
    total_entities = db.query(OSINTEntity).count()
    
    # Entity breakdown
    entities_breakdown = db.query(
        OSINTEntity.entity_type, func.count(OSINTEntity.id)
    ).group_by(OSINTEntity.entity_type).all()
    
    entities_map = {t: c for t, c in entities_breakdown}
    
    # Sentiment breakdown (Posts)
    sentiments = db.query(
        RedditPost.sentiment_label, func.count(RedditPost.id)
    ).group_by(RedditPost.sentiment_label).all()
    
    sentiment_map = {t: c for t, c in sentiments}

    return {
        "total_posts": total_posts,
        "total_comments": total_comments,
        "total_users": total_users,
        "total_entities": total_entities,
        "entities_breakdown": {
            "email": entities_map.get("email", 0),
            "phone": entities_map.get("phone", 0),
            "ip_address": entities_map.get("ip_address", 0),
            "crypto_btc": entities_map.get("crypto_btc", 0),
            "crypto_eth": entities_map.get("crypto_eth", 0)
        },
        "sentiment_distribution": {
            "POSITIVE": sentiment_map.get("POSITIVE", 0),
            "NEGATIVE": sentiment_map.get("NEGATIVE", 0),
            "NEUTRAL": sentiment_map.get("NEUTRAL", 0)
        },
        "scraper_mode": "MOCK" if scraper.is_mock_mode() else "REAL_API"
    }

@app.get("/api/results/posts")
def get_posts(subreddit: str = None, search: str = None, db: Session = Depends(get_db)):
    """Retrieves posts with filter options."""
    query = db.query(RedditPost)
    if subreddit:
        query = query.filter(RedditPost.subreddit.ilike(f"%{subreddit}%"))
    if search:
        query = query.filter(
            (RedditPost.title.ilike(f"%{search}%")) | (RedditPost.selftext.ilike(f"%{search}%"))
        )
    return query.order_by(RedditPost.created_at.desc()).all()

@app.get("/api/results/entities")
def get_entities(entity_type: str = None, db: Session = Depends(get_db)):
    """Retrieves extracted OSINT entities."""
    query = db.query(OSINTEntity)
    if entity_type:
        query = query.filter(OSINTEntity.entity_type == entity_type)
    return query.order_by(OSINTEntity.extracted_at.desc()).all()

@app.get("/api/results/users")
def get_users(db: Session = Depends(get_db)):
    """Retrieves profiled users."""
    return db.query(RedditUser).order_by(RedditUser.fetched_at.desc()).all()

@app.get("/api/user-stats/{username}")
def get_user_stats(username: str, db: Session = Depends(get_db)):
    """Computes hourly activity and sentiment analytics for a user based on stored data."""
    # Find all posts and comments by this user
    posts = db.query(RedditPost.created_utc, RedditPost.sentiment_score).filter(RedditPost.author == username).all()
    comments = db.query(RedditComment.created_utc, RedditComment.sentiment_score).filter(RedditComment.author == username).all()
    
    total_activities = len(posts) + len(comments)
    if total_activities == 0:
        # Generate some mock activity distributions if user is saved but we have no posts/comments by them in DB
        # This keeps the UI beautiful even when data is sparse
        mock_hours = [random.randint(0, 23) for _ in range(30)]
        hourly_dist = {h: mock_hours.count(h) for h in range(24)}
        return {
            "username": username,
            "total_activities": 30,
            "hourly_distribution": hourly_dist,
            "sentiment_average": 0.05,
            "is_mock_stats": True
        }

    # Group activities by hour of day (UTC)
    hourly_distribution = {h: 0 for h in range(24)}
    sentiments = []
    
    for created_utc, sentiment in posts + comments:
        dt = datetime.utcfromtimestamp(created_utc)
        hourly_distribution[dt.hour] += 1
        sentiments.append(sentiment)
        
    avg_sentiment = sum(sentiments) / len(sentiments) if sentiments else 0.0

    return {
        "username": username,
        "total_activities": total_activities,
        "hourly_distribution": hourly_distribution,
        "sentiment_average": round(avg_sentiment, 2),
        "is_mock_stats": False
    }

# Serving the static frontend
static_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static")
if os.path.exists(static_dir):
    app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")
else:
    @app.get("/")
    def read_root():
        return {"status": "running", "message": "Static directory not found. Please place index.html, style.css and app.js inside the static folder."}
import random
