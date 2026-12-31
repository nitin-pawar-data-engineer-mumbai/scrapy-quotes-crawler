import scrapy

from ..items import Author, Quote


class QuotesSpider(scrapy.Spider):
    """Crawl every page of quotes and the profile page of each author."""

    name = "quotes"
    allowed_domains = ["quotes.toscrape.com"]
    start_urls = ["https://quotes.toscrape.com/"]

    def parse(self, response):
        for quote in response.xpath('//div[@class="quote"]'):
            yield Quote(
                text=quote.xpath('./span[@class="text"]/text()').get(""),
                author=quote.xpath('.//small[@class="author"]/text()').get(""),
                tags=quote.xpath('.//a[@class="tag"]/text()').getall(),
            )
        # Scrapy skips author pages that it has already requested.
        yield from response.follow_all(
            xpath='//div[@class="quote"]//a[contains(@href, "/author/")]',
            callback=self.parse_author,
        )
        yield from response.follow_all(xpath='//li[@class="next"]/a', callback=self.parse)

    def parse_author(self, response):
        yield Author(
            name=response.xpath('//h3[@class="author-title"]/text()').get(""),
            born_date=response.xpath('//span[@class="author-born-date"]/text()').get(""),
            born_location=response.xpath(
                '//span[@class="author-born-location"]/text()'
            ).get(""),
        )
