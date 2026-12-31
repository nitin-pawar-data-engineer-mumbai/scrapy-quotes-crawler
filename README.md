# Scrapy Quotes Crawler

A Scrapy project that crawls quotes and author profiles, validates them and stores them in SQLite.

The source is [quotes.toscrape.com](https://quotes.toscrape.com), a public website made for scraping practice.

## How it works

1. The **spider** (`quotes_crawler/spiders/quotes.py`) reads each list page with XPath, follows the pagination and opens every author page.
2. The **pipelines** (`quotes_crawler/pipelines.py`) process each item in order:
   - `CleanPipeline` normalizes text and dates and drops incomplete items.
   - `DuplicatesPipeline` drops repeated items.
   - `SQLitePipeline` stores the items. Crawling again adds no copies.
3. The **settings** (`quotes_crawler/settings.py`) respect `robots.txt`, limit the speed and retry failed requests.

## Run it

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt

scrapy crawl quotes                           # saves to quotes.db
scrapy crawl quotes -O output/items.jsonl     # also exports JSON Lines
```

## Example query

```sql
SELECT a.name, a.born_date, COUNT(*) AS quotes
FROM quotes q JOIN authors a ON a.name = q.author
GROUP BY a.name, a.born_date
ORDER BY quotes DESC
LIMIT 5;
```

## Tests

```bash
python -m pytest
```

The tests use saved HTML, so they need no internet connection. GitHub Actions runs them on every push. A manual run of the workflow also crawls the live site and refreshes `sample_output/items.jsonl`.
