from dataclasses import dataclass, field


@dataclass
class Quote:
    text: str = ""
    author: str = ""
    tags: list = field(default_factory=list)


@dataclass
class Author:
    name: str = ""
    born_date: str = ""
    born_location: str = ""
