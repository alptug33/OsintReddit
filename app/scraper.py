import time
import random
import praw
from app.config import settings

class RedditScraper:
    def __init__(self):
        self.praw_client = None
        if settings.is_reddit_configured:
            try:
                self.praw_client = praw.Reddit(
                    client_id=settings.REDDIT_CLIENT_ID,
                    client_secret=settings.REDDIT_CLIENT_SECRET,
                    user_agent=settings.REDDIT_USER_AGENT,
                    username=settings.REDDIT_USERNAME,
                    password=settings.REDDIT_PASSWORD
                )
            except Exception as e:
                print(f"Error initializing PRAW, falling back to mock mode: {e}")
                self.praw_client = None

    def is_mock_mode(self) -> bool:
        return self.praw_client is None

    def scrape_subreddit(self, subreddit_name: str, limit: int = 10):
        if not self.is_mock_mode():
            try:
                subreddit = self.praw_client.subreddit(subreddit_name)
                posts_data = []
                for submission in subreddit.hot(limit=limit):
                    submission.comments.replace_more(limit=0) # flatten comments, ignore "load more"
                    comments_data = []
                    for comment in submission.comments.list()[:20]: # cap at 20 comments per post
                        comments_data.append({
                            "id": comment.id,
                            "parent_id": comment.parent_id,
                            "author": str(comment.author) if comment.author else "[deleted]",
                            "body": comment.body,
                            "score": comment.score,
                            "created_utc": comment.created_utc
                        })
                    
                    posts_data.append({
                        "id": submission.id,
                        "title": submission.title,
                        "author": str(submission.author) if submission.author else "[deleted]",
                        "url": submission.url,
                        "selftext": submission.selftext,
                        "subreddit": subreddit_name,
                        "score": submission.score,
                        "created_utc": submission.created_utc,
                        "num_comments": submission.num_comments,
                        "comments": comments_data
                    })
                return posts_data
            except Exception as e:
                print(f"Error scraping real Reddit API, falling back to mock: {e}")
        
        # Fallback Mock Data Generation
        return self._generate_mock_subreddit_data(subreddit_name, limit)

    def scrape_user(self, username: str):
        if not self.is_mock_mode():
            try:
                redditor = self.praw_client.redditor(username)
                # trigger load to check if user exists
                return {
                    "username": username,
                    "comment_karma": redditor.comment_karma,
                    "link_karma": redditor.link_karma,
                    "created_utc": redditor.created_utc,
                    "is_gold": 1 if redditor.is_gold else 0,
                    "is_employee": 1 if redditor.is_employee else 0
                }
            except Exception as e:
                print(f"Error scraping real Reddit user, falling back to mock: {e}")

        # Fallback Mock User Data
        return {
            "username": username,
            "comment_karma": random.randint(100, 50000),
            "link_karma": random.randint(50, 20000),
            "created_utc": time.time() - random.randint(86400 * 30, 86400 * 365 * 5),
            "is_gold": random.choice([0, 1]),
            "is_employee": 0
        }

    def _generate_mock_subreddit_data(self, subreddit_name: str, limit: int):
        mock_posts = []
        
        # Templates for OSINT data extraction (emails, crypto, ips, phones)
        osint_snippets = [
            "We found a leak. Contact us at security-team@leakgroup.org or call +90-532-123-4567.",
            "Malicious C2 server detected at IP 185.220.101.5. Block immediately.",
            "Ransomware group demands funds to be sent to BTC address: 1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa or ETH address: 0x71C7656EC7ab88b098defB751B7401B5f6d8976F.",
            "Our private support mail is support@uaytech-ops.net, drop us a line.",
            "The darknet vendor is active. Contact phone is +1 (555) 019-2834. Also, check their node at 103.22.201.44.",
            "If you need leaked database samples, mail blackhat-intel@protonmail.com.",
            "Transaction hashes lead to this wallet address: 3FZbgi29cpjq2GjdwV8eyHuJJnkLtktZc5.",
            "Check server status logs. Error from gateway at 192.168.1.254."
        ]

        normal_snippets = [
            "This project is absolutely amazing! The UI looks premium and the performance is smooth. 10/10.",
            "I'm having issues with the installation on Windows. Can anyone help me configure the environment?",
            "OSINT tools are becoming very powerful. The ability to scan and extract metadata automatically is key.",
            "This is very suspicious. I wouldn't trust this source. Looks like a phishing attempt.",
            "Interesting findings. Thanks for sharing this detailed analysis. Looking forward to the next update.",
            "I don't think this is legal. Scraping public forums without consent might violate Terms of Service.",
            "The community is growing fast. Glad to be a part of this research group."
        ]

        authors = ["dark_shadow_99", "cyber_detective", "uaytech_analyst", "intel_gatherer", "sec_engineer", "hack_buster", "osint_fan", "john_doe"]

        for i in range(limit):
            post_id = f"mock_{subreddit_name}_{i}_{random.randint(1000, 9999)}"
            has_osint = (i % 2 == 0) # half of the posts have OSINT targets
            
            if has_osint:
                text = f"Analyzing some threat intelligence details. {random.choice(osint_snippets)} More updates soon."
                title = f"[OSINT Alert] Suspicious data found in {subreddit_name}"
            else:
                text = random.choice(normal_snippets)
                title = f"Discussion on {subreddit_name} topics - Part {i+1}"

            # Comments generation
            comments = []
            num_comments = random.randint(2, 6)
            for j in range(num_comments):
                comm_id = f"comm_{post_id}_{j}"
                comment_has_osint = (j == 1 and not has_osint) # ensure some comments have OSINT targets too
                
                if comment_has_osint:
                    comm_text = f"Additional intelligence: Check the admin email dev-ops@shadowintel.net or call +44-20-7946-0921."
                else:
                    comm_text = random.choice(normal_snippets)

                comments.append({
                    "id": comm_id,
                    "parent_id": post_id,
                    "author": random.choice(authors),
                    "body": comm_text,
                    "score": random.randint(-5, 100),
                    "created_utc": time.time() - random.randint(600, 86400)
                })

            mock_posts.append({
                "id": post_id,
                "title": title,
                "author": random.choice(authors),
                "url": f"https://www.reddit.com/r/{subreddit_name}/comments/{post_id}",
                "selftext": text,
                "subreddit": subreddit_name,
                "score": random.randint(0, 1000),
                "created_utc": time.time() - i * 3600,
                "num_comments": num_comments,
                "comments": comments
            })

        return mock_posts
