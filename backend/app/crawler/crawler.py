
import time
from collections import deque
from urllib.parse import urljoin, urlparse, urldefrag
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup
from sqlalchemy.orm import Session

from backend.app.database.connection import SessionLocal
from backend.app.models.source import Source
from backend.app.models.document import Document
from backend.app.search.indexer import index_document


USER_AGENT = "DevSearchBot/1.0"
REQUEST_DELAY = 1
DEFAULT_MAX_PAGES = 10


def normalize_url(url: str) -> str:
    """Supprime les fragments et normalise une URL."""
    return urldefrag(url.strip())[0]


def get_robots_parser(base_url: str):
    """Charge les règles robots.txt du site."""
    parsed = urlparse(base_url)
    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"

    parser = RobotFileParser()
    parser.set_url(robots_url)

    try:
        response = requests.get(
            robots_url,
            headers={"User-Agent": USER_AGENT},
            timeout=10
        )

        if response.status_code == 200:
            parser.parse(response.text.splitlines())
        elif response.status_code == 404:
            parser.parse(["User-agent: *", "Allow: /"])
        else:
            return None

        return parser

    except requests.RequestException:
        return None


def extract_page(html: str, url: str):
    """Extrait le titre, le texte et la langue d'une page HTML."""
    soup = BeautifulSoup(html, "html.parser")

    for element in soup([
        "script", "style", "nav", "footer",
        "header", "noscript", "svg"
    ]):
        element.decompose()

    title = soup.title.get_text(" ", strip=True) if soup.title else url

    html_tag = soup.find("html")
    language = "fr"

    if html_tag and html_tag.get("lang"):
        language = html_tag["lang"].lower().split("-")[0]

    content = soup.get_text(" ", strip=True)

    return title[:500], content, language


def crawl_source(source_id: int, max_pages: int = DEFAULT_MAX_PAGES):
    """Collecte les pages HTML d'une source autorisée."""

    db: Session = SessionLocal()
    collected = 0

    try:
        source = db.get(Source, source_id)

        if source is None or not source.is_active:
            return {
                "source_id": source_id,
                "collected": 0,
                "message": "Source inexistante ou inactive."
            }

        start_url = normalize_url(source.url)
        parsed_start = urlparse(start_url)

        if parsed_start.scheme not in ("http", "https"):
            return {
                "source_id": source_id,
                "collected": 0,
                "message": "URL non autorisée."
            }

        allowed_domain = parsed_start.netloc.lower()
        robots = get_robots_parser(start_url)

        if robots is None:
            return {
                "source_id": source_id,
                "collected": 0,
                "message": "Impossible de vérifier robots.txt. Collecte annulée."
            }

        session = requests.Session()
        session.headers.update({"User-Agent": USER_AGENT})

        queue = deque([start_url])
        visited = set()

        while queue and len(visited) < max_pages:
            url = normalize_url(queue.popleft())

            if url in visited:
                continue

            parsed_url = urlparse(url)

            if (
                parsed_url.scheme not in ("http", "https")
                or parsed_url.netloc.lower() != allowed_domain
            ):
                continue

            if not robots.can_fetch(USER_AGENT, url):
                visited.add(url)
                continue

            visited.add(url)

            try:
                response = session.get(
                    url,
                    timeout=15,
                    allow_redirects=True
                )
                response.raise_for_status()

                # Ne collecter que les pages HTML.
                content_type = response.headers.get(
                    "Content-Type", ""
                ).lower()

                if "text/html" not in content_type:
                    continue

                # Ne pas suivre une redirection vers un autre domaine.
                final_url = normalize_url(response.url)

                if urlparse(final_url).netloc.lower() != allowed_domain:
                    continue

                title, content, language = extract_page(
                    response.text,
                    final_url
                )

                if len(content) < 100:
                    continue

                existing = db.query(Document).filter_by(
                    url=final_url
                ).first()

                if existing:
                    existing.title = title
                    existing.content = content
                    existing.language = language
                    existing.source_id = source.id
                    document = existing
                else:
                    document = Document(
                        title=title,
                        url=final_url,
                        content=content,
                        language=language,
                        document_type="html",
                        source_id=source.id
                    )
                    db.add(document)

                db.commit()
                db.refresh(document)

                index_document(document)
                collected += 1

                # Découvrir les liens internes du site.
                soup = BeautifulSoup(response.text, "html.parser")

                for link in soup.find_all("a", href=True):
                    next_url = normalize_url(
                        urljoin(final_url, link["href"])
                    )

                    next_parsed = urlparse(next_url)

                    if (
                        next_parsed.scheme in ("http", "https")
                        and next_parsed.netloc.lower() == allowed_domain
                        and next_url not in visited
                    ):
                        queue.append(next_url)

                time.sleep(REQUEST_DELAY)

            except requests.RequestException:
                continue

        session.close()

        return {
            "source_id": source_id,
            "collected": collected,
            "message": "Collecte terminée."
        }

    finally:
        db.close()


def crawl_all_sources(max_pages: int = DEFAULT_MAX_PAGES):
    """Lance la collecte pour toutes les sources actives."""

    db: Session = SessionLocal()

    try:
        source_ids = [
            source.id
            for source in db.query(Source).filter(
                Source.is_active.is_(True)
            ).all()
        ]
    finally:
        db.close()

    results = []

    for source_id in source_ids:
        result = crawl_source(source_id, max_pages)
        results.append(result)

    return results
