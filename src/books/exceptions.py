class BooksError(Exception):
    """Базовая ошибка приложения."""


class ExternalToolError(BooksError):
    """Внешний конвертер не найден / упал / таймаут."""


class RouteNotFoundError(BooksError):
    """Нет маршрута конвертации между форматами."""


class FormatDetectionError(BooksError):
    """Не удалось определить формат файла."""


class SourceError(BooksError):
    """Ошибка источника книг (поиск/скачивание)."""


class QuotaExceededError(SourceError):
    """Исчерпаны лимиты всех ботов источника."""
