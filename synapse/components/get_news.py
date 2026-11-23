
import feedparser
import requests
from bs4 import BeautifulSoup
from synapse.utils.logger import get_logger
from synapse.utils.llm_utils import generate_content

logger = get_logger(__name__)


class NewsScraper:

    def __init__(self):
        self.rss_url = (
            "https://techcrunch.com/category/artificial-intelligence/feed/"
        )

        self.headers = {
            "User-Agent": "Mozilla/5.0"
        }

    def extract(self, date):

        main_data = []

        try:
            # Fetch AI news using RSS
            feed = feedparser.parse(self.rss_url)

            if not feed.entries:
                logger.error("No RSS news articles found.")
                return []

            for article in feed.entries[:10]:

                title = article.get("title", "No title")
                url = article.get("link", "")
                published = article.get("published", date)

                content = ""

                # Extract article content
                try:
                    response = requests.get(
                        url,
                        headers=self.headers,
                        timeout=20
                    )

                    response.raise_for_status()

                    soup = BeautifulSoup(
                        response.text,
                        "html.parser"
                    )

                    paragraphs = soup.select("p")

                    content = "\n".join(
                        p.get_text(strip=True)
                        for p in paragraphs
                    )

                except Exception as e:
                    logger.warning(
                        f"Article extraction failed: {str(e)}"
                    )

                if not content:
                    content = title

                # Generate AI summary
                try:
                    news_summary = generate_content(
                        prompt_name="summary_prompt",
                        article=content[:12000]
                    )

                    summary = ""

                    if news_summary and getattr(
                        news_summary, "candidates", None
                    ):
                        candidate = news_summary.candidates[0]

                        if candidate and candidate.content:
                            summary = "".join(
                                part.text
                                for part in candidate.content.parts
                                if hasattr(part, "text")
                            )

                    if not summary:
                        summary = content[:500]

                except Exception as e:
                    logger.error(
                        f"AI summary failed: {str(e)}"
                    )
                    summary = content[:500]

                main_data.append({
                    "title": title,
                    "url": url,
                    "section": "Artificial Intelligence",
                    "date": published,
                    "author": "Not available",
                    "content": content,
                    "summary": summary
                })

            logger.info(
                f"Successfully fetched {len(main_data)} news articles."
            )

            return main_data

        except Exception as e:
            logger.error(
                f"Failed to extract news: {str(e)}"
            )
            return []

