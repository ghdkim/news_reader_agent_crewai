import os
import re
from typing import Final
from urllib.parse import urlparse

from bs4 import BeautifulSoup
from crewai.tools import tool
from crewai_tools import SerperDevTool
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright


MAX_ARTICLE_CHARACTERS: Final[int] = 20_000
MIN_ARTICLE_WORDS: Final[int] = 100


serper_api_key = os.getenv("SERPER_API_KEY")

if not serper_api_key:
    raise ValueError(
        "SERPER_API_KEY is missing. Add it to your .env file."
    )


search_tool = SerperDevTool(
    n_results=8,
)


@tool("Scrape news article")
def scrape_tool(url: str) -> str:
    """
    Read one individual news article from a complete URL.

    The input must be one complete URL beginning with http:// or https://.
    The tool returns the article URL, publisher domain, title, publication
    date, and cleaned article text.

    Do not pass multiple URLs in one tool call.
    """

    url = url.strip()

    if not url.startswith(("http://", "https://")):
        return (
            "SCRAPE_FAILED\n"
            "Reason: Input must be one complete HTTP or HTTPS URL."
        )

    parsed_url = urlparse(url)

    if not parsed_url.netloc:
        return (
            "SCRAPE_FAILED\n"
            "Reason: The URL does not contain a valid domain."
        )

    print(f"\nScraping URL: {url}")

    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)

            context = browser.new_context(
                user_agent=(
                    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/125.0.0.0 Safari/537.36"
                ),
                locale="en-US",
            )

            page = context.new_page()

            response = page.goto(
                url,
                wait_until="domcontentloaded",
                timeout=30_000,
            )

            if response is not None and response.status >= 400:
                browser.close()

                return (
                    "SCRAPE_FAILED\n"
                    f"URL: {url}\n"
                    f"Reason: Website returned HTTP {response.status}."
                )

            try:
                page.wait_for_load_state(
                    "networkidle",
                    timeout=8_000,
                )
            except PlaywrightTimeoutError:
                # Many news websites continuously load ads and trackers.
                # We can still use the HTML already loaded.
                pass

            html = page.content()
            browser.close()

    except PlaywrightTimeoutError:
        return (
            "SCRAPE_FAILED\n"
            f"URL: {url}\n"
            "Reason: The page took too long to load."
        )

    except Exception as exc:
        return (
            "SCRAPE_FAILED\n"
            f"URL: {url}\n"
            f"Reason: {type(exc).__name__}: {exc}"
        )

    soup = BeautifulSoup(html, "html.parser")

    remove_unwanted_elements(soup)

    title = extract_title(soup)
    publication_date = extract_publication_date(soup)
    publisher = extract_publisher(soup, parsed_url.netloc)
    article_text = extract_article_text(soup)

    word_count = len(article_text.split())

    if word_count < MIN_ARTICLE_WORDS:
        return (
            "SCRAPE_FAILED\n"
            f"URL: {url}\n"
            f"Title: {title}\n"
            f"Publisher: {publisher}\n"
            f"Word count: {word_count}\n"
            "Reason: No substantial article body was found."
        )

    was_truncated = False

    if len(article_text) > MAX_ARTICLE_CHARACTERS:
        article_text = article_text[:MAX_ARTICLE_CHARACTERS].rsplit(
            " ",
            1,
        )[0]

        was_truncated = True

    result = (
        "SCRAPE_SUCCESS\n"
        f"URL: {url}\n"
        f"Publisher: {publisher}\n"
        f"Title: {title}\n"
        f"Publication date: {publication_date}\n"
        f"Word count: {word_count}\n"
        f"Text truncated: {was_truncated}\n\n"
        f"ARTICLE TEXT:\n{article_text}"
    )

    return result


def remove_unwanted_elements(soup: BeautifulSoup) -> None:
    """Remove elements that usually contain navigation, ads, or scripts."""

    unwanted_tags = [
        "header",
        "footer",
        "nav",
        "aside",
        "script",
        "style",
        "noscript",
        "iframe",
        "form",
        "button",
        "input",
        "select",
        "textarea",
        "svg",
        "canvas",
        "audio",
        "video",
        "embed",
        "object",
    ]

    for tag in soup.find_all(unwanted_tags):
        tag.decompose()

    unwanted_patterns = re.compile(
        r"(advertisement|newsletter|subscription|cookie|"
        r"social-share|related-stories|recommended)",
        re.IGNORECASE,
    )

    for element in soup.find_all(
        attrs={
            "class": unwanted_patterns,
        }
    ):
        element.decompose()


def extract_title(soup: BeautifulSoup) -> str:
    """Extract the best available article title."""

    metadata_options = [
        ("property", "og:title"),
        ("name", "twitter:title"),
    ]

    for attribute, value in metadata_options:
        metadata = soup.find(
            "meta",
            attrs={attribute: value},
        )

        if metadata and metadata.get("content"):
            return clean_text(str(metadata["content"]))

    heading = soup.find("h1")

    if heading:
        heading_text = clean_text(
            heading.get_text(" ", strip=True)
        )

        if heading_text:
            return heading_text

    if soup.title and soup.title.string:
        return clean_text(soup.title.string)

    return "Unknown title"


def extract_publication_date(soup: BeautifulSoup) -> str:
    """Extract common article publication-date metadata."""

    date_metadata = [
        {"property": "article:published_time"},
        {"name": "article:published_time"},
        {"name": "date"},
        {"name": "pubdate"},
        {"name": "publish-date"},
        {"name": "publication_date"},
        {"itemprop": "datePublished"},
    ]

    for attributes in date_metadata:
        tag = soup.find("meta", attrs=attributes)

        if tag and tag.get("content"):
            return clean_text(str(tag["content"]))

    time_tag = soup.find("time")

    if time_tag:
        datetime_value = time_tag.get("datetime")

        if datetime_value:
            return clean_text(str(datetime_value))

        visible_date = time_tag.get_text(" ", strip=True)

        if visible_date:
            return clean_text(visible_date)

    return "Unknown publication date"


def extract_publisher(
    soup: BeautifulSoup,
    fallback_domain: str,
) -> str:
    """Extract publisher metadata or fall back to the website domain."""

    publisher_options = [
        ("property", "og:site_name"),
        ("name", "application-name"),
    ]

    for attribute, value in publisher_options:
        metadata = soup.find(
            "meta",
            attrs={attribute: value},
        )

        if metadata and metadata.get("content"):
            return clean_text(str(metadata["content"]))

    return fallback_domain.removeprefix("www.")


def extract_article_text(soup: BeautifulSoup) -> str:
    """Extract readable article paragraphs from the page."""

    article = soup.find("article")

    if article:
        container = article
    else:
        main = soup.find("main")
        container = main if main else soup.body

    if container is None:
        return ""

    elements = container.find_all(
        [
            "p",
            "h2",
            "h3",
            "blockquote",
        ]
    )

    cleaned_paragraphs: list[str] = []

    for element in elements:
        text = clean_text(
            element.get_text(" ", strip=True)
        )

        # Very short text is usually a label, menu item, or caption.
        if len(text) < 40:
            continue

        cleaned_paragraphs.append(text)

    # Remove exact duplicates while preserving their original order.
    unique_paragraphs = list(
        dict.fromkeys(cleaned_paragraphs)
    )

    return "\n\n".join(unique_paragraphs)


def clean_text(value: str) -> str:
    """Replace repeated whitespace with one normal space."""

    return re.sub(r"\s+", " ", value).strip()