from enum import StrEnum


class Format(StrEnum):
    DOC = "doc"
    DOCX = "docx"
    PDF = "pdf"
    EPUB = "epub"
    FB2 = "fb2"
    MD = "md"
    RTF = "rtf"
    DJVU = "djvu"
    HTML = "html"
    TXT = "txt"


class JobStatus(StrEnum):
    PENDING = "pending"
    RUNNING = "running"
    DONE = "done"
    FAILED = "failed"
