import sqlite3

import pytest
from scrapy.exceptions import DropItem
from scrapy.http import HtmlResponse

from quotes_crawler.items import Author, Quote
from quotes_crawler.pipelines import CleanPipeline, DuplicatesPipeline, SQLitePipeline
from quotes_crawler.spiders.quotes import QuotesSpider

LIST_PAGE = """
<div class="quote"><span class="text">“Hello”</span>
  <span>by <small class="author">Jane Doe</small>
  <a href="/author/Jane-Doe">(about)</a></span>
  <div class="tags"><a class="tag">life</a><a class="tag">fun</a></div></div>
<ul><li class="next"><a href="/page/2/">Next</a></li></ul>
"""


def response(html):
    return HtmlResponse("https://quotes.toscrape.com/", body=html, encoding="utf-8")


def test_list_page_gives_quote_author_link_and_next_page():
    quote, author_page, next_page = QuotesSpider().parse(response(LIST_PAGE))
    assert quote == Quote("“Hello”", "Jane Doe", ["life", "fun"])
    assert author_page.url.endswith("/author/Jane-Doe")
    assert next_page.url.endswith("/page/2/")


def test_clean_pipeline():
    clean = CleanPipeline()
    author = clean.process_item(Author(" Jane \n Doe ", "March 14, 1879", "in Ulm, Germany"))
    assert author == Author("Jane Doe", "1879-03-14", "Ulm, Germany")
    with pytest.raises(DropItem):
        clean.process_item(Quote(text="", author="Jane Doe"))


def test_duplicates_are_dropped():
    pipeline = DuplicatesPipeline()
    pipeline.process_item(Quote("Hello", "Jane Doe"))
    with pytest.raises(DropItem):
        pipeline.process_item(Quote("Hello", "Jane Doe"))


def test_sqlite_pipeline_adds_no_copies(tmp_path):
    path = tmp_path / "test.db"
    for _ in range(2):
        pipeline = SQLitePipeline(path)
        pipeline.open_spider()
        pipeline.process_item(Quote("Hello", "Jane Doe", ["life", "fun"]))
        pipeline.close_spider()
    rows = sqlite3.connect(path).execute("SELECT * FROM quotes").fetchall()
    assert rows == [("Hello", "Jane Doe", "life|fun")]
