from sqlalchemy import Column, Integer, String, Text, Boolean, ForeignKey
from db import Base

class Site(Base):
    __tablename__ = "sites"
    site_id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    rss_url = Column(String, nullable=False)
    last_scraped = Column(String, nullable=True)

class Article(Base):
    __tablename__ = "articles"
    article_id = Column(Integer, primary_key=True, autoincrement=True)
    site_id = Column(Integer, ForeignKey("sites.site_id"), nullable=False)

    url = Column(String, nullable=False, unique=True)
    title = Column(String, nullable=True)
    author = Column(String, nullable=True)
    published_at = Column(String, nullable=True)
    image_url = Column(String, nullable=True)
    content = Column(Text, nullable=True)

    visible = Column(Boolean, default=False)
