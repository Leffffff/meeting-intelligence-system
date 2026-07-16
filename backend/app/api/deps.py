"""FastAPI dependency providers."""

from functools import lru_cache

from app.core.config import get_settings
from app.core.usage import UsageRecorder, get_usage_recorder
from app.rag.embeddings import EmbeddingClient, create_embedding_client
from app.rag.insights import AnthropicInsightsExtractor, InsightsExtractor
from app.rag.llm import AnswerClient, AnthropicAnswerClient
from app.rag.vector_store import ChromaVectorStore, VectorStore
from app.storage.meeting_repository import JsonMeetingRepository, MeetingRepository


@lru_cache
def _repository() -> JsonMeetingRepository:
    """Process-wide singleton repository rooted at the configured data dir."""
    return JsonMeetingRepository(get_settings().data_dir)


def get_meeting_repository() -> MeetingRepository:
    """Dependency returning the meeting repository (overridable in tests)."""
    return _repository()


@lru_cache
def _embedding_client() -> EmbeddingClient:
    return create_embedding_client(get_settings(), get_usage_recorder())


def get_embedding_client() -> EmbeddingClient:
    """Dependency returning the configured embedding client (overridable in tests)."""
    return _embedding_client()


@lru_cache
def _vector_store() -> ChromaVectorStore:
    return ChromaVectorStore(get_settings().chroma_persist_dir)


def get_vector_store() -> VectorStore:
    """Dependency returning the ChromaDB vector store (overridable in tests)."""
    return _vector_store()


@lru_cache
def _answer_client() -> AnthropicAnswerClient:
    settings = get_settings()
    return AnthropicAnswerClient(
        settings.anthropic_api_key, settings.anthropic_model, get_usage_recorder()
    )


def get_answer_client() -> AnswerClient:
    """Dependency returning the Anthropic answer client (overridable in tests)."""
    return _answer_client()


@lru_cache
def _insights_extractor() -> AnthropicInsightsExtractor:
    settings = get_settings()
    return AnthropicInsightsExtractor(
        settings.anthropic_api_key, settings.anthropic_model, get_usage_recorder()
    )


def get_insights_extractor() -> InsightsExtractor:
    """Dependency returning the insights extractor (overridable in tests)."""
    return _insights_extractor()


def get_recorder() -> UsageRecorder:
    """Dependency returning the process-wide usage recorder."""
    return get_usage_recorder()
