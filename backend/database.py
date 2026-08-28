from datetime import datetime

from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    Text,
    DateTime
)

from sqlalchemy.orm import (
    declarative_base,
    sessionmaker
)


DATABASE_URL = "sqlite:///./review_history.db"


engine = create_engine(
    DATABASE_URL,
    connect_args={
        "check_same_thread": False
    }
)


SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


Base = declarative_base()


class ReviewHistory(Base):

    __tablename__ = "review_history"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    pr_number = Column(
        Integer,
        nullable=False
    )

    repository = Column(
        String(255),
        nullable=False
    )

    pr_title = Column(
        String(500)
    )

    author = Column(
        String(255)
    )

    pr_url = Column(
        String(1000)
    )

    files_changed = Column(
        Integer
    )

    lines_added = Column(
        Integer
    )

    lines_deleted = Column(
        Integer
    )

    total_issues = Column(
        Integer
    )

    critical_count = Column(
        Integer
    )

    high_count = Column(
        Integer
    )

    medium_count = Column(
        Integer
    )

    low_count = Column(
        Integer
    )

    review_summary = Column(
        Text
    )

    review_date = Column(
        DateTime,
        default=datetime.utcnow
    )


Base.metadata.create_all(
    bind=engine
)