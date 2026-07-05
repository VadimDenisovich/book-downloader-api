from books.sources.base import BaseSource


def get_sources() -> list[BaseSource]:
    """Все включённые источники. Новый источник — добавить импорт и элемент списка."""
    from books.sources.archive_org import ArchiveOrgSource
    from books.sources.gutenberg import GutenbergSource

    sources: list[BaseSource] = [GutenbergSource(), ArchiveOrgSource()]
    # Шаблоны подключаются здесь же, когда будут настроены:
    # from books.sources.generic_api import GenericApiSource
    # from books.sources.telegram_bots import TelegramBotsSource
    return sources
