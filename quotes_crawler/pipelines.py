import sqlite3
from datetime import datetime

from scrapy.exceptions import DropItem

from .items import Author, Quote


def squeeze(value):
    return " ".join(value.split())


class CleanPipeline:
    """Normalize the text and drop items without the required fields."""

    def process_item(self, item):
        if isinstance(item, Quote):
            item.text = squeeze(item.text).strip("“”")
            item.author = squeeze(item.author)
            if not item.text or not item.author:
                raise DropItem("Quote without text or author")
        elif isinstance(item, Author):
            item.name = squeeze(item.name)
            if not item.name:
                raise DropItem("Author without name")
            item.born_location = squeeze(item.born_location).removeprefix("in ")
            born = datetime.strptime(squeeze(item.born_date), "%B %d, %Y")
            item.born_date = born.date().isoformat()
        return item


class DuplicatesPipeline:
    def __init__(self):
        self.seen = set()

    def process_item(self, item):
        if isinstance(item, Quote):
            key = ("quote", item.text, item.author)
        else:
            key = ("author", item.name)
        if key in self.seen:
            raise DropItem(f"Duplicate {key[0]}")
        self.seen.add(key)
        return item


class SQLitePipeline:
    """Store the items. Crawling again updates rows and adds no copies."""

    SCHEMA = """
        CREATE TABLE IF NOT EXISTS authors (
            name TEXT PRIMARY KEY, born_date TEXT, born_location TEXT
        );
        CREATE TABLE IF NOT EXISTS quotes (
            text TEXT, author TEXT, tags TEXT, PRIMARY KEY (text, author)
        );
    """

    def __init__(self, path):
        self.path = path

    @classmethod
    def from_crawler(cls, crawler):
        return cls(crawler.settings.get("SQLITE_PATH"))

    def open_spider(self):
        self.db = sqlite3.connect(self.path)
        self.db.executescript(self.SCHEMA)

    def close_spider(self):
        self.db.commit()
        self.db.close()

    def process_item(self, item):
        if isinstance(item, Quote):
            self.db.execute(
                "INSERT OR REPLACE INTO quotes VALUES (?, ?, ?)",
                (item.text, item.author, "|".join(item.tags)),
            )
        else:
            self.db.execute(
                "INSERT OR REPLACE INTO authors VALUES (?, ?, ?)",
                (item.name, item.born_date, item.born_location),
            )
        return item
