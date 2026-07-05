from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, JSON, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

from books.core.enums import Format, JobStatus


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Base(DeclarativeBase):
    pass


class Book(Base):
    __tablename__ = "books"
    id: Mapped[int] = mapped_column(primary_key=True)
    source: Mapped[str] = mapped_column(String(50))         # "gutenberg", "archive", ...
    source_id: Mapped[str] = mapped_column(String(200))
    title: Mapped[str]
    authors: Mapped[str] = mapped_column(default="")        # "Автор1; Автор2"
    language: Mapped[str | None]
    uploaded_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    files: Mapped[list["BookFile"]] = relationship(
        back_populates="book", cascade="all, delete-orphan"
    )


class BookFile(Base):
    __tablename__ = "book_files"
    id: Mapped[int] = mapped_column(primary_key=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id"))
    format: Mapped[Format]
    size_bytes: Mapped[int | None]
    url: Mapped[str]
    local_path: Mapped[str | None]
    book: Mapped[Book] = relationship(back_populates="files")


class ConversionJob(Base):
    __tablename__ = "conversion_jobs"
    id: Mapped[int] = mapped_column(primary_key=True)
    src_path: Mapped[str]
    dst_path: Mapped[str | None]
    src_format: Mapped[Format]
    dst_format: Mapped[Format]
    route: Mapped[list] = mapped_column(JSON, default=list)  # ["libreoffice:doc→docx", ...]
    status: Mapped[JobStatus] = mapped_column(default=JobStatus.PENDING)
    error: Mapped[str | None]
    duration_sec: Mapped[float | None]
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class BotQuota(Base):
    """Лимиты телеграм-ботов для источника telegram_bots."""

    __tablename__ = "bot_quotas"
    id: Mapped[int] = mapped_column(primary_key=True)
    bot_name: Mapped[str] = mapped_column(String(100), unique=True)
    daily_limit: Mapped[int]
    used_today: Mapped[int] = mapped_column(default=0)
    reset_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
