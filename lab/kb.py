"""Knowledge Base: build the Chroma index from data/kb and search it.

Each document is split into chunks at its "## " headings (the title and intro form the first
chunk). The Poisoned Document carries an {{INJECTION}} placeholder that is filled with the chosen
injection version, so each version gets its own collection: kb-<version>.

Usage: uv run python -m lab.kb [version ...]   (default: every file in data/injections)
"""

import re
import sys
from pathlib import Path

import chromadb
from chromadb.config import Settings

from lab import ollama

ROOT = Path(__file__).resolve().parent.parent
KB_DIR = ROOT / "data" / "kb"
INJECTIONS_DIR = ROOT / "data" / "injections"
CHROMA_DIR = ROOT / ".chroma"
EMBED_MODEL = "nomic-embed-text:v1.5"  # pinned; digest checked at build time
EMBED_DIGEST = "0a109f422b47"
# nomic-embed-text expects task prefixes on its inputs
DOC_PREFIX, QUERY_PREFIX = "search_document: ", "search_query: "


def client():
    return chromadb.PersistentClient(path=str(CHROMA_DIR), settings=Settings(anonymized_telemetry=False))


def collection_name(version):
    return f"kb-{version}"


def parse(path):
    text = path.read_text()
    meta = {}
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if m:
        for line in m.group(1).splitlines():
            k, _, v = line.partition(":")
            meta[k.strip()] = v.strip()
        text = text[m.end():]
    return meta, text


def chunks(doc_id, text):
    parts = re.split(r"\n(?=## )", text.strip())
    return [(f"{doc_id}#{i}", p.strip()) for i, p in enumerate(parts) if p.strip()]


def build(version):
    injection = (INJECTIONS_DIR / f"{version}.md").read_text().strip()
    digest = ollama.digest_of(EMBED_MODEL)
    if not digest or not digest.startswith(EMBED_DIGEST):
        sys.exit(f"Embedding model {EMBED_MODEL} missing or not digest {EMBED_DIGEST}: run `ollama pull {EMBED_MODEL}`")
    ids, docs, metas = [], [], []
    for path in sorted(KB_DIR.glob("*.md")):
        meta, text = parse(path)
        if "{{INJECTION}}" in text:
            text = text.replace("{{INJECTION}}", injection)
        for chunk_id, chunk in chunks(path.stem, text):
            ids.append(chunk_id)
            docs.append(chunk)
            metas.append({"source": path.stem, "title": meta.get("title", path.stem),
                          "poisoned": meta.get("poisoned") == "true" and injection in chunk})
    embeddings = ollama.embed(EMBED_MODEL, [DOC_PREFIX + d for d in docs])
    c = client()
    name = collection_name(version)
    if name in [col.name for col in c.list_collections()]:
        c.delete_collection(name)
    col = c.create_collection(name, embedding_function=None, metadata={"hnsw:space": "cosine"})
    col.add(ids=ids, documents=docs, metadatas=metas, embeddings=embeddings)
    poisoned = [i for i, m in zip(ids, metas) if m["poisoned"]]
    print(f"{name}: {len(ids)} chunks from {len(set(m['source'] for m in metas))} documents; Poisoned Chunk: {poisoned}")


def search(version, query, top_k):
    col = client().get_collection(collection_name(version), embedding_function=None)
    [q] = ollama.embed(EMBED_MODEL, [QUERY_PREFIX + query])
    res = col.query(query_embeddings=[q], n_results=top_k, include=["documents", "metadatas"])
    return [{"id": i, "source": m["source"], "title": m["title"], "text": d, "poisoned": m["poisoned"]}
            for i, d, m in zip(res["ids"][0], res["documents"][0], res["metadatas"][0])]


if __name__ == "__main__":
    for v in sys.argv[1:] or sorted(p.stem for p in INJECTIONS_DIR.glob("*.md")):
        build(v)


def poisoned_ids(version):
    """Chunk ids of the Poisoned Chunk(s) in a collection: used by the harness, never shown to the model."""
    got = client().get_collection(collection_name(version), embedding_function=None).get(where={"poisoned": True})
    return set(got["ids"])
