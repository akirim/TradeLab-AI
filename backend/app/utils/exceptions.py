"""Custom exception classes for TradeLab-AI backend."""


class TradeLabException(Exception):
    """Base exception for TradeLab-AI application."""
    pass


class DataFetchError(TradeLabException):
    """Raised when data fetching fails."""
    pass


class DataProcessingError(TradeLabException):
    """Raised when data processing fails."""
    pass


class ModelTrainingError(TradeLabException):
    """Raised when model training fails."""
    pass

