from db import engine, Base
from models import Site
from datetime import datetime, timedelta
from db import SessionLocal
from models import Site

Base.metadata.create_all(bind=engine)

db = SessionLocal()

def add_site(site_id, name, rss_url):
    db.add(Site(
        site_id=site_id,
        name=name,
        rss_url=rss_url,
        last_scraped=(datetime.now() - timedelta(hours=6)).isoformat()
    ))

add_site(
    1,
    "Latvijas Sabiedriskais Medijs",
    "https://www.lsm.lv/rss/?lang=lv&catid=14"
)

add_site(
    2,
    "Delfi Ziņas",
    "https://www.delfi.lv/rss/index.xml"
)

db.commit()
db.close()