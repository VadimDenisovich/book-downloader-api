from books.convert.adapters.base import BaseAdapter
from books.convert.adapters.calibre import CalibreAdapter
from books.convert.adapters.djvu import DjvuAdapter
from books.convert.adapters.docling import DoclingAdapter
from books.convert.adapters.libreoffice import LibreOfficeAdapter
from books.convert.adapters.ocrmypdf import OcrAdapter
from books.convert.adapters.pandoc import PandocAdapter
from books.convert.adapters.passthrough import PassthroughAdapter

ALL_ADAPTERS: list[BaseAdapter] = [
    CalibreAdapter(),
    PandocAdapter(),
    LibreOfficeAdapter(),
    DjvuAdapter(),
    OcrAdapter(),
    PassthroughAdapter(),
    DoclingAdapter(),
]
