from datetime import datetime

import feedparser
import httpx
from bs4 import BeautifulSoup
from dateutil import parser as date_parser

from db import SessionLocal
from models import Site, Article


def extract_article_fields(html):
    soup = BeautifulSoup(html, "html.parser")

    def meta(name=None, prop=None):
        if prop:
            tag = soup.find("meta", attrs={"property": prop})
        else:
            tag = soup.find("meta", attrs={"name": name})
        if tag and tag.get("content"):
            return tag["content"].strip()
        return None

    title = meta(prop="og:title")
    image_url = meta(prop="og:image")
    author = meta(name="author")

    for bad in soup(["script", "style", "noscript"]):
        bad.decompose()
    content = soup.get_text(" ", strip=True)[:20000]

    return {
        "title": title,
        "author": author,
        "image_url": image_url,
        "content": content,
    }


def scrape_site(site_id: int):
    db = SessionLocal()
    try:
        site = db.get(Site, site_id)
        if not site:
            raise ValueError("Vietne nav atrasta")

        rss_url = site.rss_url
        last_scraped = date_parser.parse(site.last_scraped).replace(tzinfo=None)
        now = datetime.now()


        with httpx.Client(headers={"User-Agent": "SimpleRSSScraper/1.0"}) as client:
            # 1) iegūst RSS saturu
            try:
                r = client.get(rss_url, follow_redirects=True, timeout=10)
                r.raise_for_status()
            except Exception:
                return {"error": "RSS plūsma nav sasniedzama."}

            feed = feedparser.parse(r.text)

            # 2) katram no saņemtajiem rakstu ierakstiem
            for e in feed.entries:
                url = getattr(e, "link", None)
                if not url:
                    continue

                published_dt = date_parser.parse(e.published).replace(tzinfo=None)

                # datums un laiks ir nākotnē
                if published_dt > now:
                    continue

                # publicēšanas datums un laiks pārsniedz vietnes pēdējās rasmošanas laiku
                if last_scraped and published_dt <= last_scraped:
                    continue

                # jau eksistē ieraksts ar šo URL
                if db.query(Article).filter(Article.url == url).first():
                    continue

                # rasmo iegūto URL
                try:
                    ar = client.get(url, follow_redirects=True, timeout=15)
                    if ar.status_code >= 400: continue
                    html = ar.text
                except Exception:
                    continue

                published = published_dt.isoformat()
                fields = extract_article_fields(html)

                article = Article(
                    site_id=site_id,
                    url=url,
                    title=fields["title"],
                    author=fields["author"],
                    published_at=published_dt.isoformat(),
                    image_url=fields["image_url"],
                    content=fields["content"],
                    visible=False,
                )
                db.add(article)
                db.commit()

        # 3) atjauno pēdējo rasmošanu
        site.last_scraped = datetime.now().isoformat()
        db.commit()

        return {"status": "ok"}
    
    finally:
        db.close()