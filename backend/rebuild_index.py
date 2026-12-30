
from backend.app.search.indexer import rebuild_index


if __name__ == "__main__":
    total = rebuild_index()

    print(f"Indexation terminée : {total} document(s) indexé(s).")
