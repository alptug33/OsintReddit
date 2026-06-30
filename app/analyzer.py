import re
from typing import Dict, List, Tuple

# Regex Patterns
EMAIL_PATTERN = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
PHONE_PATTERN = r'(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'
IP_PATTERN = r'\b(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\b'

# BTC: matches Legacy (1...), P2SH (3...) and Bech32 (bc1...)
# ETH: matches 0x... (40 hex characters)
CRYPTO_PATTERNS = {
    "BTC": r'\b(?:[13][a-km-zA-HJ-NP-Z1-9]{25,34}|bc1[ac-hj-np-z02-9]{11,71})\b',
    "ETH": r'\b0x[a-fA-F0-9]{40}\b'
}

# Simple Lexicon for Rule-Based Sentiment Analysis
POSITIVE_WORDS = {
    'great', 'awesome', 'amazing', 'good', 'love', 'perfect', 'best', 'excellent',
    'glad', 'happy', 'fantastic', 'nice', 'helpful', 'thanks', 'thank', 'cool',
    'progress', 'success', 'legal', 'trust', 'secure', 'safe', 'resolved'
}

NEGATIVE_WORDS = {
    'bad', 'worst', 'phishing', 'leak', 'suspicious', 'malicious', 'scam', 'fake',
    'hate', 'error', 'fail', 'failure', 'broken', 'issue', 'problem', 'illegal',
    'ransomware', 'attack', 'threat', 'vulnerability', 'warning', 'danger', 'risk',
    'compromised', 'phish', 'spam', 'abuse', 'hack'
}

class OSINTAnalyzer:
    @staticmethod
    def extract_entities(text: str) -> List[Dict[str, str]]:
        if not text:
            return []

        entities = []

        # Extract Emails
        emails = re.findall(EMAIL_PATTERN, text)
        for email in set(emails):
            entities.append({"type": "email", "value": email, "context": OSINTAnalyzer._get_context(text, email)})

        # Extract Phone Numbers
        phones = re.findall(PHONE_PATTERN, text)
        for phone in set(phones):
            # Clean and filter short numbers that might just be formatting
            clean_phone = re.sub(r'[-.\s\(\)]', '', phone)
            if len(clean_phone) >= 7:
                entities.append({"type": "phone", "value": phone, "context": OSINTAnalyzer._get_context(text, phone)})

        # Extract IP Addresses
        ips = re.findall(IP_PATTERN, text)
        for ip in set(ips):
            # Avoid loopbacks or local IPs if needed, but in OSINT we track everything
            entities.append({"type": "ip_address", "value": ip, "context": OSINTAnalyzer._get_context(text, ip)})

        # Extract Cryptocurrencies
        for coin, pattern in CRYPTO_PATTERNS.items():
            wallets = re.findall(pattern, text)
            for wallet in set(wallets):
                entities.append({"type": f"crypto_{coin.lower()}", "value": wallet, "context": OSINTAnalyzer._get_context(text, wallet)})

        return entities

    @staticmethod
    def analyze_sentiment(text: str) -> Tuple[float, str]:
        if not text:
            return 0.0, "NEUTRAL"

        # Tokenize and normalize text
        words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
        if not words:
            return 0.0, "NEUTRAL"

        pos_count = sum(1 for word in words if word in POSITIVE_WORDS)
        neg_count = sum(1 for word in words if word in NEGATIVE_WORDS)

        total = pos_count + neg_count
        if total == 0:
            return 0.0, "NEUTRAL"

        # Sentiment score from -1.0 to 1.0
        score = (pos_count - neg_count) / total
        
        if score > 0.15:
            label = "POSITIVE"
        elif score < -0.15:
            label = "NEGATIVE"
        else:
            label = "NEUTRAL"

        return round(score, 2), label

    @staticmethod
    def _get_context(text: str, match: str, window: int = 40) -> str:
        """Extracts context surrounding the matched string."""
        idx = text.find(match)
        if idx == -1:
            return match
        
        start = max(0, idx - window)
        end = min(len(text), idx + len(match) + window)
        
        context = text[start:end]
        if start > 0:
            context = "..." + context
        if end < len(text):
            context = context + "..."
            
        return context.strip()
