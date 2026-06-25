import json
import logging
from datetime import datetime
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import Case, CaseEvent, Subscription
from app.services.scraper import scrape_all_rss, scrape_google_news
from app.services.nlp import extract_entities, _detect_status
from app.services.notifier import send_case_update_email
from app.tasks import celery_app

logger = logging.getLogger(__name__)


def _existing_urls(db: Session) -> set:
    urls = set()
    for case in db.query(Case).all():
        sources = case.sources
        if isinstance(sources, str):
            try:
                sources = json.loads(sources)
            except (json.JSONDecodeError, TypeError):
                sources = []
        if isinstance(sources, list):
            for s in sources:
                if isinstance(s, dict) and "url" in s:
                    urls.add(s["url"])
    return urls


def _title_similarity(t1: str, t2: str) -> float:
    s1, s2 = t1.lower(), t2.lower()
    words1, words2 = set(s1.split()), set(s2.split())
    if not words1 or not words2:
        return 0.0
    intersection = words1 & words2
    union = words1 | words2
    return len(intersection) / len(union)


def _store_article(db: Session, article: dict, existing_urls: set, existing_titles: list) -> dict:
    if article["url"] in existing_urls:
        return {"status": "duplicate_url"}

    for t in existing_titles:
        if _title_similarity(article["title"], t) > 0.8:
            return {"status": "duplicate_title"}

    entities = extract_entities(article["title"], article["text"])
    status = _detect_status(article["text"])

    publish_date = None
    if article.get("publish_date"):
        try:
            publish_date = datetime.fromisoformat(article["publish_date"]).date()
        except Exception:
            pass

    category = article.get("category", "news")

    case = Case(
        title=article["title"],
        victim_name=entities.get("victim_name"),
        victim_age=entities.get("victim_age"),
        victim_gender=entities.get("victim_gender"),
        accused_name=entities.get("accused_name"),
        location_city=entities.get("location_city"),
        location_district=entities.get("location_district"),
        location_province=entities.get("location_province"),
        case_number=entities.get("case_number"),
        current_status=status or "reported",
        incident_date=publish_date,
        category=category,
        victim_photo_url=article.get("victim_photo_url"),
        accused_photo_url=article.get("accused_photo_url"),
        sources=[{
            "url": article["url"],
            "source": article["source"],
            "title": article["title"],
            "date": article["publish_date"],
            "image": article.get("top_image"),
        }],
    )
    db.add(case)
    db.flush()

    event = CaseEvent(
        case_id=case.id,
        status=status or "reported",
        description=f"Case detected from {article['source']}: {article['title']}",
        source_url=article["url"],
        event_date=publish_date or datetime.now().date(),
    )
    db.add(event)
    db.flush()

    subscriptions = db.query(Subscription).filter(Subscription.case_id == case.id).all()
    for sub in subscriptions:
        if sub.email:
            try:
                send_case_update_email(
                    to_email=sub.email,
                    case_title=case.title,
                    old_status="new",
                    new_status=status or "reported",
                    case_url=f"https://adaaltpk.org/cases/{case.id}",
                )
            except Exception as e:
                print(f"Failed to notify subscriber {sub.email}: {e}")

    existing_urls.add(article["url"])
    existing_titles.append(article["title"])
    return {"status": "new", "case_id": str(case.id)}


def run_scrape(source_fn, source_label: str) -> dict:
    articles = source_fn()
    if not articles:
        return {"source": source_label, "found": 0, "new": 0, "duplicates": 0}

    db = SessionLocal()
    new_count = 0
    dup_count = 0
    try:
        urls = _existing_urls(db)
        titles = [c.title for c in db.query(Case).all()]

        for article in articles:
            result = _store_article(db, article, urls, titles)
            if result["status"] == "new":
                new_count += 1
            else:
                dup_count += 1

        db.commit()
    except Exception as e:
        db.rollback()
        logger.error(f"Scrape error ({source_label}): {e}")
        return {"source": source_label, "error": str(e)}
    finally:
        db.close()

    return {"source": source_label, "found": len(articles), "new": new_count, "duplicates": dup_count}


def scrape_and_store():
    results = []
    results.append(run_scrape(scrape_all_rss, "rss_feeds"))
    return results


@celery_app.task
def scheduled_scrape():
    results = []
    results.append(run_scrape(scrape_all_rss, "rss_feeds"))
    logger.info(f"Scheduled scrape complete: {results}")
    return results


@celery_app.task
def google_news_scrape():
    result = run_scrape(scrape_google_news, "google_news")
    logger.info(f"Google News scrape complete: {result}")
    return result
