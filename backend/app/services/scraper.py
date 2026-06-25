import hashlib
import email.utils
import feedparser
from datetime import datetime
from typing import Optional
from urllib.parse import urlparse

RSS_FEEDS = {
    "dawn": "https://www.dawn.com/feeds/home",
    "tribune": "https://tribune.com.pk/feed",
    "geo": "https://www.geo.tv/rss",
    "ary": "https://arynews.tv/feed",
    "samaa": "https://www.samaa.tv/rss/feed",
    "thenews": "https://www.thenews.com.pk/rss/1/16",
}

GBV_KEYWORDS = [
    "rape", "murder", "killed", "assault", "harassment", "violence",
    "sexual", "abuse", "honour killing", "domestic violence", "acid attack",
    "child abuse", "gang rape", "tortured", "strangled", "molest",
    "victim", "accused", "convict", "acquit", "fir", "arrest",
    "عصمت دری", "قتل", "تشدد", "زیادتی", "عزت کے نام پر قتل",
]

STATUS_KEYWORDS = {
    "fir": "fir_filed",
    "arrested": "arrested",
    "charged": "arrested",
    "trial": "trial",
    "court": "trial",
    "convict": "verdict",
    "convicted": "verdict",
    "acquit": "verdict",
    "acquitted": "verdict",
    "sentenced": "verdict",
    "appeal": "appeal",
}


def parse_feed_date(entry):
    if hasattr(entry, 'published_parsed') and entry.published_parsed:
        try:
            return datetime(*entry.published_parsed[:6]).isoformat()
        except Exception:
            pass
    if hasattr(entry, 'published') and entry.published:
        try:
            parsed = email.utils.parsedate(entry.published)
            if parsed:
                return datetime(*parsed[:6]).isoformat()
        except Exception:
            pass
    if hasattr(entry, 'updated_parsed') and entry.updated_parsed:
        try:
            return datetime(*entry.updated_parsed[:6]).isoformat()
        except Exception:
            pass
    return None


def _is_gbv_article(title: str, summary: str) -> bool:
    content = (title + " " + summary).lower()
    return any(kw.lower() in content for kw in GBV_KEYWORDS)


def _detect_status(text: str) -> Optional[str]:
    text_lower = text.lower()
    for keyword, status in STATUS_KEYWORDS.items():
        if keyword in text_lower:
            return status
    return None


def _make_article_id(url: str) -> str:
    return hashlib.md5(url.encode()).hexdigest()


def _extract_image(entry) -> Optional[str]:
    if hasattr(entry, 'media_content') and entry.media_content:
        for media in entry.media_content:
            url = media.get('url', '')
            if url:
                return url
    if hasattr(entry, 'media_thumbnail') and entry.media_thumbnail:
        url = entry.media_thumbnail[0].get('url', '')
        if url:
            return url
    if hasattr(entry, 'links'):
        for link in entry.links:
            if link.get('type', '').startswith('image'):
                return link.get('href', '')
    if hasattr(entry, 'enclosures') and entry.enclosures:
        for enc in entry.enclosures:
            url = enc.get('href', '') or enc.get('url', '')
            if url:
                return url
    return None


def _assign_image_to_person(image_url: str, title: str, summary: str, victim_name: Optional[str],
                            accused_name: Optional[str]) -> dict:
    result = {"victim_photo_url": None, "accused_photo_url": None}
    if not image_url:
        return result

    content = (title + " " + summary).lower()
    if victim_name and victim_name.lower() in content:
        idx = content.find(victim_name.lower())
        snippet = content[max(0, idx - 30):idx + len(victim_name) + 30]
        if any(w in snippet for w in ["victim", "deceased", "survivor", "killed", "murdered"]):
            result["victim_photo_url"] = image_url
            return result
    if accused_name and accused_name.lower() in content:
        idx = content.find(accused_name.lower())
        snippet = content[max(0, idx - 30):idx + len(accused_name) + 30]
        if any(w in snippet for w in ["accused", "suspect", "arrested", "culprit"]):
            result["accused_photo_url"] = image_url
            return result
    return result


def scrape_rss_feed(source_name: str, feed_url: str) -> list[dict]:
    articles = []
    try:
        feed = feedparser.parse(feed_url)
    except Exception as e:
        print(f"Failed to parse RSS feed {feed_url}: {e}")
        return articles

    for entry in feed.entries[:30]:
        title = entry.get('title', '')
        summary = entry.get('summary', '') or entry.get('description', '') or ''
        link = entry.get('link', '')

        if not title or not link:
            continue

        published = parse_feed_date(entry)

        image_url = _extract_image(entry)

        from app.services.nlp import extract_entities, classify_article
        entities = extract_entities(title, summary)

        category = classify_article(title, summary)

        photo_assignment = _assign_image_to_person(
            image_url, title, summary,
            entities.get("victim_name"), entities.get("accused_name")
        )

        articles.append({
            "article_id": _make_article_id(link),
            "title": title,
            "text": summary[:5000],
            "url": link,
            "source": source_name,
            "publish_date": published,
            "top_image": image_url,
            "category": category,
            "victim_photo_url": photo_assignment["victim_photo_url"],
            "accused_photo_url": photo_assignment["accused_photo_url"],
        })

    return articles


def scrape_all_rss() -> list[dict]:
    all_articles = []
    for name, url in RSS_FEEDS.items():
        try:
            articles = scrape_rss_feed(name, url)
            all_articles.extend(articles)
            print(f"RSS {name}: {len(articles)} articles")
        except Exception as e:
            print(f"RSS feed {name} failed: {e}")
    return all_articles


def scrape_google_news() -> list[dict]:
    feed_url = "https://news.google.com/rss/search?q=rape+murder+pakistan&hl=en-PK&gl=PK&ceid=PK:en"
    try:
        feed = feedparser.parse(feed_url)
    except Exception as e:
        print(f"Google News RSS failed: {e}")
        return []

    articles = []
    for entry in feed.entries[:20]:
        title = entry.get('title', '')
        summary = entry.get('summary', '') or ''
        link = entry.get('link', '')

        if not title or not link:
            continue

        published = parse_feed_date(entry)

        image_url = _extract_image(entry)

        from app.services.nlp import extract_entities, classify_article
        entities = extract_entities(title, summary)

        category = classify_article(title, summary)

        photo_assignment = _assign_image_to_person(
            image_url, title, summary,
            entities.get("victim_name"), entities.get("accused_name")
        )

        articles.append({
            "article_id": _make_article_id(link),
            "title": title,
            "text": summary[:5000],
            "url": link,
            "source": "google_news",
            "publish_date": published,
            "top_image": image_url,
            "category": category,
            "victim_photo_url": photo_assignment["victim_photo_url"],
            "accused_photo_url": photo_assignment["accused_photo_url"],
        })

    print(f"Google News: {len(articles)} articles")
    return articles


async def scrape_all_sources() -> list[dict]:
    return scrape_all_rss()
