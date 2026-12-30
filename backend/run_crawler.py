
from backend.app.crawler.crawler import crawl_all_sources


if __name__ == "__main__":
    print("=== DEMARRAGE DE LA COLLECTE DEVSEARCH ===")

    results = crawl_all_sources(max_pages=10)

    total = 0

    for result in results:
        print(
            f"Source {result['source_id']} : "
            f"{result['collected']} document(s) - "
            f"{result['message']}"
        )

        total += result["collected"]

    print("-----------------------------------------")
    print(f"Total des documents collectés : {total}")
    print("=== COLLECTE TERMINEE ===")
