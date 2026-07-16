"""Chat router: answer questions over the transcript corpus with citations."""

from fastapi import APIRouter, Depends

from app.api.deps import get_answer_client, get_embedding_client, get_vector_store
from app.core.config import get_settings
from app.core.errors import GuardrailError
from app.models.chat import ChatRequest, ChatResponse
from app.rag.embeddings import EmbeddingClient
from app.rag.llm import AnswerClient
from app.rag.pipeline import answer_question
from app.rag.vector_store import VectorStore

router = APIRouter(tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    embedder: EmbeddingClient = Depends(get_embedding_client),
    vector_store: VectorStore = Depends(get_vector_store),
    answer_client: AnswerClient = Depends(get_answer_client),
) -> ChatResponse:
    """Answer a question, optionally scoped to a single meeting, with citations."""
    settings = get_settings()
    question = request.question.strip()
    if len(question) > settings.max_question_chars:
        raise GuardrailError(
            f"Question exceeds the {settings.max_question_chars} character limit."
        )
    return answer_question(
        question,
        request.meeting_id,
        embedder=embedder,
        vector_store=vector_store,
        answer_client=answer_client,
        top_k=settings.retrieval_top_k,
        score_threshold=settings.retrieval_score_threshold,
    )
