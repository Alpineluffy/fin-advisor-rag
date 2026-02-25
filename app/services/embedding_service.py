# app/services/embedding_service.py
# ==================================
# This service converts text into "embeddings" — arrays of numbers (vectors)
# that capture the MEANING of the text.
#
# HOW EMBEDDINGS WORK:
# "The stock price went up" → [0.12, -0.45, 0.78, ...] (384 numbers)
# "Shares increased in value" → [0.11, -0.43, 0.80, ...] (similar numbers!)
# "I like pizza" → [0.92, 0.15, -0.33, ...] (very different numbers)
#
# Similar meanings → similar vectors → we can find relevant text by comparing vectors!
#
# We use the "all-MiniLM-L6-v2" model which:
# - Runs locally (no API calls, no cost, no data leaving your machine)
# - Is fast (~100 embeddings/second)
# - Produces 384-dimensional vectors
# - Is good enough for most RAG use cases

from sentence_transformers import SentenceTransformer
from app.config import get_settings

settings = get_settings()


class EmbeddingService:
    """Converts text to vector embeddings using a local model."""

    def __init__(self):
        # Load the model — this downloads it the first time (~80MB)
        # After that, it's cached locally.
        print(f"Loading embedding model: {settings.embedding_model}...")
        self.model = SentenceTransformer(settings.embedding_model)
        print("Embedding model loaded!")

    def embed_text(self, text: str) -> list[float]:
        """
        Convert a single piece of text to a vector embedding.

        Args:
            text: Any string of text

        Returns:
            A list of 384 floats representing the text's meaning
        """
        # .encode() runs the text through the neural network
        # .tolist() converts from numpy array to Python list
        embedding = self.model.encode(text)
        return embedding.tolist()

    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """
        Convert multiple texts to embeddings at once (much faster than one by one).

        Args:
            texts: List of strings

        Returns:
            List of embeddings (same order as input texts)
        """
        # batch_size=32 means process 32 texts at a time through the model
        # show_progress_bar=True shows a progress bar for large batches
        embeddings = self.model.encode(
            texts,
            batch_size=32,
            show_progress_bar=len(texts) > 10,
        )
        return embeddings.tolist()
