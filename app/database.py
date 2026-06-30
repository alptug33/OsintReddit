from sqlalchemy import create_engine, Column, String, Integer, Float, ForeignKey, DateTime, Text
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
from datetime import datetime
from app.config import settings

Base = declarative_base()

class RedditPost(Base):
    __tablename__ = "reddit_posts"

    id = Column(String, primary_key=True)
    title = Column(String, nullable=False)
    author = Column(String, nullable=True)
    url = Column(String, nullable=True)
    selftext = Column(Text, nullable=True)
    subreddit = Column(String, nullable=False, index=True)
    score = Column(Integer, default=0)
    created_utc = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    num_comments = Column(Integer, default=0)
    
    # OSINT analysis columns
    sentiment_score = Column(Float, default=0.0)  # -1 to +1
    sentiment_label = Column(String, default="NEUTRAL")  # POSITIVE, NEGATIVE, NEUTRAL
    
    comments = relationship("RedditComment", back_populates="post", cascade="all, delete-orphan")

class RedditComment(Base):
    __tablename__ = "reddit_comments"

    id = Column(String, primary_key=True)
    post_id = Column(String, ForeignKey("reddit_posts.id"), nullable=False)
    parent_id = Column(String, nullable=True)
    author = Column(String, nullable=True)
    body = Column(Text, nullable=False)
    score = Column(Integer, default=0)
    created_utc = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # OSINT analysis columns
    sentiment_score = Column(Float, default=0.0)
    sentiment_label = Column(String, default="NEUTRAL")

    post = relationship("RedditPost", back_populates="comments")

class RedditUser(Base):
    __tablename__ = "reddit_users"

    username = Column(String, primary_key=True)
    comment_karma = Column(Integer, default=0)
    link_karma = Column(Integer, default=0)
    created_utc = Column(Float, nullable=True)
    is_gold = Column(Integer, default=0)  # 0 or 1
    is_employee = Column(Integer, default=0)
    fetched_at = Column(DateTime, default=datetime.utcnow)

class OSINTEntity(Base):
    __tablename__ = "osint_entities"

    id = Column(Integer, primary_key=True, autoincrement=True)
    source_type = Column(String, nullable=False)  # 'post' or 'comment'
    source_id = Column(String, nullable=False, index=True)
    entity_type = Column(String, nullable=False, index=True)  # 'email', 'phone', 'crypto', 'ip'
    entity_value = Column(String, nullable=False)
    context = Column(Text, nullable=True)
    extracted_at = Column(DateTime, default=datetime.utcnow)

# Engine and Session setup
engine = create_engine(settings.DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
