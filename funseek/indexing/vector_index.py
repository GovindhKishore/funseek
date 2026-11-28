from pathlib import Path
from dataclasses import dataclass

import chromadb
from chromadb.api.models.Collection import Collection
from chromadb.errors import NotFoundError

from funseek.parsing.parser import FunctionInfo

CHROMA_BATCH_SIZE = 4000


@dataclass
class VectorIndex:
    collection: Collection

    @classmethod
    def build(
            cls,
            functions: list[FunctionInfo],
            persist: bool,
            collection_name: str | None = None,
            persist_path: Path | None = None,
    ) -> "VectorIndex":

        if not functions:
            raise ValueError("Cannot build VectorIndex with an empty list of functions.")
        if persist and not collection_name:
            raise ValueError("collection_name is required when persistent client is used.")
        if persist and persist_path is None:
            raise ValueError("persist_path is required when persist=True.")

        if persist:
            client = chromadb.PersistentClient(path=str(persist_path))
            try:
                client.delete_collection(name=collection_name)
            except NotFoundError:
                pass
            name = collection_name
        else:
            client = chromadb.EphemeralClient()
            name = collection_name or "temp_collection"

        collection = client.create_collection(name=name, metadata={"hnsw:space": "cosine"}) # automatically uses all-mini-lm

        ids = [f"{func.file.as_posix()}:{func.name}:{func.line}" for func in functions]
        documents = [func.composite_doc for func in functions]
        metadatas = [
            {
                "file": func.file.as_posix(),
                "name": func.name,
                "line": func.line,
                "doc_string": func.doc_string if func.doc_string is not None else "",
                "class_name": func.class_name if func.class_name is not None else "",
            }
            for func in functions
        ]

        for i in range(0, len(ids), CHROMA_BATCH_SIZE):
            collection.add(
                ids=ids[i:i + CHROMA_BATCH_SIZE],
                metadatas=metadatas[i:i + CHROMA_BATCH_SIZE],
                documents=documents[i:i + CHROMA_BATCH_SIZE],
            )

        return cls(collection=collection)

    @classmethod
    def load(
        cls,
        collection_name: str,
        persist_path: Path,
    ) -> "VectorIndex":

        client = chromadb.PersistentClient(path=str(persist_path))

        try:
            collection = client.get_collection(name=collection_name)
        except NotFoundError as e:
            raise ValueError(
                f"No collection named '{collection_name}' found at: {persist_path}"
            ) from e

        return cls(collection=collection)

    @classmethod
    def delete(cls, collection_name: str, persist_path: Path) -> None:
        client = chromadb.PersistentClient(path=str(persist_path))
        try:
            client.delete_collection(name=collection_name)
        except NotFoundError:
            pass