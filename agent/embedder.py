import os
import hashlib
import logging
from typing import Optional
import chromadb
from sentence_transformers import SentenceTransformer

logger = logging.getLogger(__name__)
_model: Optional[SentenceTransformer] = None
_client = None
CHROMA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "chroma_db")

def get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model

def get_client():
    global _client
    if _client is None:
        os.makedirs(CHROMA_PATH, exist_ok=True)
        _client = chromadb.PersistentClient(path=CHROMA_PATH)
    return _client

def _collection_name(product_name: str) -> str:
    safe = "".join(c if c.isalnum() or c in "-_" else "_" for c in product_name).lower()
    return f"prod_{safe}"[:63]

def get_collection(product_name: str):
    client = get_client()
    return client.get_or_create_collection(name=_collection_name(product_name), metadata={"hnsw:space": "cosine"})

def reset_collection(product_name: str):
    """Delete a product's existing vectors so a re-run starts from a clean slate
    (prevents stale chunks — e.g. garbled text — from lingering after re-OCR)."""
    client = get_client()
    try:
        client.delete_collection(name=_collection_name(product_name))
    except Exception:
        pass

def embed_chunks(product_name, filename, file_type, chunks, progress_callback=None):
    if not chunks:
        return 0
    model = get_model()
    collection = get_collection(product_name)
    batch_size = 32
    stored = 0
    for i in range(0, len(chunks), batch_size):
        batch = chunks[i:i + batch_size]
        embeddings = model.encode(batch, show_progress_bar=False).tolist()
        ids, metas = [], []
        for j, chunk in enumerate(batch):
            ids.append(hashlib.md5(f"{filename}_{i+j}_{chunk[:40]}".encode()).hexdigest())
            metas.append({"filename": filename, "file_type": file_type, "product": product_name})
        collection.upsert(ids=ids, embeddings=embeddings, documents=batch, metadatas=metas)
        stored += len(batch)
        if progress_callback:
            progress_callback(stored / len(chunks))
    return stored

def query_collection(product_name, query, n_results=8, file_type_filter=None):
    model = get_model()
    collection = get_collection(product_name)
    q_emb = model.encode([query])[0].tolist()
    where = {"file_type": file_type_filter} if file_type_filter else None
    try:
        count = collection.count()
        if count == 0:
            return []
        results = collection.query(
            query_embeddings=[q_emb],
            n_results=min(n_results, count),
            where=where,
            include=["documents","metadatas","distances"]
        )
    except Exception as e:
        logger.warning(f"Query error: {e}")
        return []
    chunks = []
    if results and results["documents"]:
        for doc, meta, dist in zip(results["documents"][0], results["metadatas"][0], results["distances"][0]):
            chunks.append({"text": doc, "filename": meta.get("filename",""), "file_type": meta.get("file_type",""), "relevance": round(1-dist,3)})
    return chunks

def list_products():
    client = get_client()
    cols = client.list_collections()
    return [c.name.replace("prod_","").replace("_"," ").title() for c in cols if c.name.startswith("prod_")]

def get_product_stats(product_name):
    try:
        col = get_collection(product_name)
        count = col.count()
        files = []
        if count > 0:
            res = col.get(include=["metadatas"], limit=count)
            files = list(set(m["filename"] for m in res["metadatas"]))
        return {"chunk_count": count, "files": files}
    except Exception:
        return {"chunk_count": 0, "files": []}
