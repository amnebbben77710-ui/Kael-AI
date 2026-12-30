"""Optional document extraction and ChromaDB indexing."""
from __future__ import annotations
from pathlib import Path

SUPPORTED = {".txt", ".pdf", ".epub"}

def extract_text(path: str | Path) -> str:
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix not in SUPPORTED:
        raise ValueError(f"Unsupported file type: {suffix}")
    if suffix == ".txt":
        return path.read_text(encoding="utf-8", errors="replace")
    if suffix == ".pdf":
        from pypdf import PdfReader
        return "\n".join(page.extract_text() or "" for page in PdfReader(str(path)).pages)
    from ebooklib import epub
    from bs4 import BeautifulSoup
    book = epub.read_epub(str(path))
    chunks = []
    for item in book.get_items():
        if item.get_type() == 9:
            chunks.append(BeautifulSoup(item.get_content(), "html.parser").get_text(" ", strip=True))
    return "\n".join(chunks)

def index_document(path: str | Path, persist_dir: str = "data/chroma") -> int:
    text = extract_text(path)
    if not text.strip():
        return 0
    import chromadb
    client = chromadb.PersistentClient(path=persist_dir)
    collection = client.get_or_create_collection("kael_knowledge")
    pieces = [text[i:i+1200] for i in range(0, len(text), 1000)]
    collection.add(
        ids=[f"{Path(path).stem}-{i}" for i in range(len(pieces))],
        documents=pieces,
        metadatas=[{"source": Path(path).name} for _ in pieces],
    )
    return len(pieces)

def retrieve(query: str, persist_dir: str = "data/chroma", limit: int = 4) -> list[str]:
    import chromadb
    client = chromadb.PersistentClient(path=persist_dir)
    collection = client.get_or_create_collection("kael_knowledge")
    if collection.count() == 0:
        return []
    result = collection.query(query_texts=[query], n_results=min(limit, collection.count()))
    return (result.get("documents") or [[]])[0]
