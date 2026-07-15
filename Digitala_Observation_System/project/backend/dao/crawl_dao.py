from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import Optional, List
from datetime import datetime
from models.crawl import CrawlSource, CrawledData
import json


class CrawlSourceDao:
    @staticmethod
    def get_all(db: Session, keyword: Optional[str] = None) -> List[CrawlSource]:
        q = db.query(CrawlSource)
        if keyword:
            q = q.filter(CrawlSource.name.contains(keyword))
        return q.order_by(desc(CrawlSource.created_at)).all()

    @staticmethod
    def get_by_id(db: Session, source_id: int) -> Optional[CrawlSource]:
        return db.query(CrawlSource).filter(CrawlSource.id == source_id).first()

    @staticmethod
    def create(db: Session, **kwargs) -> CrawlSource:
        source = CrawlSource(**kwargs)
        db.add(source)
        db.commit()
        db.refresh(source)
        return source

    @staticmethod
    def update(db: Session, source_id: int, **kwargs) -> Optional[CrawlSource]:
        source = db.query(CrawlSource).filter(CrawlSource.id == source_id).first()
        if not source:
            return None
        for k, v in kwargs.items():
            if v is not None:
                setattr(source, k, v)
        db.commit()
        db.refresh(source)
        return source

    @staticmethod
    def delete(db: Session, source_id: int) -> bool:
        source = db.query(CrawlSource).filter(CrawlSource.id == source_id).first()
        if not source:
            return False
        db.delete(source)
        db.commit()
        return True

    @staticmethod
    def increment_crawled(db: Session, source_id: int, count: int):
        source = db.query(CrawlSource).filter(CrawlSource.id == source_id).first()
        if source:
            source.total_crawled = (source.total_crawled or 0) + count
            source.last_crawled_at = datetime.now()
            db.commit()


class CrawledDataDao:
    @staticmethod
    def get_all(db: Session, status: Optional[str] = None, source_id: Optional[int] = None,
                keyword: Optional[str] = None, limit: int = 100, offset: int = 0) -> List[CrawledData]:
        q = db.query(CrawledData)
        if status:
            q = q.filter(CrawledData.status == status)
        if source_id:
            q = q.filter(CrawledData.source_id == source_id)
        if keyword:
            q = q.filter(CrawledData.keyword.contains(keyword))
        return q.order_by(desc(CrawledData.created_at)).offset(offset).limit(limit).all()

    @staticmethod
    def get_by_id(db: Session, data_id: int) -> Optional[CrawledData]:
        return db.query(CrawledData).filter(CrawledData.id == data_id).first()

    @staticmethod
    def create(db: Session, **kwargs) -> CrawledData:
        data = CrawledData(**kwargs)
        db.add(data)
        db.commit()
        db.refresh(data)
        return data

    @staticmethod
    def batch_create(db: Session, items: list) -> list:
        results = []
        for item in items:
            data = CrawledData(**item)
            db.add(data)
            results.append(data)
        db.commit()
        for d in results:
            db.refresh(d)
        return results

    @staticmethod
    def update_status(db: Session, data_id: int, status: str) -> Optional[CrawledData]:
        data = db.query(CrawledData).filter(CrawledData.id == data_id).first()
        if not data:
            return None
        data.status = status
        if status == "saved":
            data.saved_at = datetime.now()
        db.commit()
        db.refresh(data)
        return data

    @staticmethod
    def batch_update_status(db: Session, data_ids: list, status: str) -> int:
        count = 0
        for did in data_ids:
            data = db.query(CrawledData).filter(CrawledData.id == did).first()
            if data:
                data.status = status
                if status == "saved":
                    data.saved_at = datetime.now()
                count += 1
        db.commit()
        return count

    @staticmethod
    def delete(db: Session, data_id: int) -> bool:
        data = db.query(CrawledData).filter(CrawledData.id == data_id).first()
        if not data:
            return False
        db.delete(data)
        db.commit()
        return True

    @staticmethod
    def count(db: Session, status: Optional[str] = None) -> int:
        q = db.query(CrawledData)
        if status:
            q = q.filter(CrawledData.status == status)
        return q.count()
