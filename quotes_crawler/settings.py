BOT_NAME = "quotes_crawler"
SPIDER_MODULES = ["quotes_crawler.spiders"]
USER_AGENT = "quotes-crawler (portfolio project)"

# Be polite to the website.
ROBOTSTXT_OBEY = True
CONCURRENT_REQUESTS_PER_DOMAIN = 4
DOWNLOAD_DELAY = 0.25
AUTOTHROTTLE_ENABLED = True
RETRY_TIMES = 3

ITEM_PIPELINES = {
    "quotes_crawler.pipelines.CleanPipeline": 100,
    "quotes_crawler.pipelines.DuplicatesPipeline": 200,
    "quotes_crawler.pipelines.SQLitePipeline": 300,
}
SQLITE_PATH = "quotes.db"
FEED_EXPORT_ENCODING = "utf-8"
