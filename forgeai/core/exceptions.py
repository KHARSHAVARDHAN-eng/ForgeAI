from typing import Optional, Dict, Any

class ForgeAIError(Exception):
    """Base exception for all ForgeAI errors."""
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}


class LLMError(ForgeAIError):
    """Exceptions raised when LLM calls fail or return invalid structures."""
    pass


class WorkflowError(ForgeAIError):
    """Exceptions raised when LangGraph workflow execution fails or state invariants are violated."""
    pass


class RepositoryError(ForgeAIError):
    """Exceptions raised during database, cache, or vector store operations."""
    pass


class ValidationError(ForgeAIError):
    """Exceptions raised during inputs, outputs, or state validation."""
    pass
