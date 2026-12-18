"""Mensajes del bot: arman el texto que ve la persona a partir del resumen."""

import html
import unicodedata
import urllib.parse
from datetime import date

from tendencias_bot import textos
from tendencias_bot.domain.categories import BotCategory
from tendencias_bot.domain.summary import SHOWN_CATEGORIES, Summary
from tendencias_bot.domain.trend import Headline, Trend

TELEGRAM_LIMIT = 4096
DETAIL_SIZE = 10


def format_volume(volume: int) -> str:
    if volume >= 2_000_000:
        return textos.MILLIONS.format(count=volume // 1_000_000)
    if volume >= 1_000_000:
        return textos.MILLION_ONE
    if volume >= 1000:
        return textos.THOUSANDS.format(count=volume // 1000)
    return f"{volume}+"


def format_date(value: date) -> str:
    month = textos.MONTHS[value.month - 1]
    return textos.DATE_TEXT.format(day=value.day, month=month, year=value.year)


def trend_line(trend: Trend) -> str:
    if trend.volume is None:
        return f"• {trend.term}"
    return f"• {trend.term} ({format_volume(trend.volume)})"


def header_lines(data_date: date, today: date) -> list[str]:
    lines = [textos.DATE_LINE.format(date=format_date(data_date))]
    if data_date != today:
        lines.insert(0, textos.STALE_NOTICE.format(date=format_date(data_date)))
    return lines


def summary_message(summary: Summary, data_date: date, today: date) -> str:
    lines = header_lines(data_date, today)
    for item in summary.categories:
        emoji, name = textos.CATEGORY_NAMES[item.category.value]
        lines += ["", textos.CATEGORY_LINE.format(emoji=emoji, name=name, total=item.total)]
        lines += [trend_line(trend) for trend in item.top] or [textos.NO_TRENDS]
    if summary.others:
        lines += ["", textos.OTHERS_LINE.format(total=len(summary.others))]
    lines += ["", textos.DETAIL_INVITE]
    return "\n".join(lines)


def others_message(summary: Summary, data_date: date, today: date) -> str:
    header = "\n".join(header_lines(data_date, today))
    if not summary.others:
        return f"{header}\n\n{textos.NO_OTHERS}"
    lines = [trend_line(trend) for trend in summary.others]
    for shown in range(len(lines), -1, -1):
        body = lines[:shown]
        if shown < len(lines):
            body.append(textos.MORE_TRENDS.format(count=len(lines) - shown))
        message = "\n".join([header, "", *body])
        if len(message) <= TELEGRAM_LIMIT:
            return message
    return header


def no_data_message() -> str:
    return textos.NO_DATA


def start_message() -> str:
    return textos.START


def _plain(text: str) -> str:
    """Minúsculas, sin acentos y sin emojis ni símbolos al inicio."""
    decomposed = unicodedata.normalize("NFD", text.strip().lower())
    plain = "".join(char for char in decomposed if not unicodedata.combining(char))
    start = next((index for index, char in enumerate(plain) if char.isalnum()), len(plain))
    return plain[start:].strip()


def is_see_others(text: str) -> bool:
    return _plain(text) == textos.SEE_OTHERS


def is_cancel(text: str) -> bool:
    return _plain(text) == textos.CANCEL_WORD


def _category_names() -> dict[str, BotCategory]:
    names = {}
    for category in SHOWN_CATEGORIES:
        full_name = _plain(textos.CATEGORY_NAMES[category.value][1])
        names[full_name] = category
        names[full_name.split()[0]] = category
    return names


def category_for(text: str) -> BotCategory | None:
    return _category_names().get(_plain(text))


def headline_line(headline: Headline) -> str:
    title = headline.title
    if headline.source and title.endswith(f" | {headline.source}"):
        title = title[: -len(f" | {headline.source}")]
    if not headline.source:
        return textos.HEADLINE_LINE_NO_SOURCE.format(title=html.escape(title))
    return textos.HEADLINE_LINE.format(
        title=html.escape(title), source=html.escape(headline.source)
    )


def news_url(term: str) -> str:
    return textos.NEWS_SEARCH_URL.format(query=urllib.parse.quote_plus(term))


def _trend_block(trend: Trend) -> list[str]:
    lines = [html.escape(trend_line(trend))]
    if trend.headlines:
        lines.append(headline_line(trend.headlines[0]))
    link = html.escape(news_url(trend.term))
    lines.append(textos.SEE_MORE_LINK.format(url=link, text=textos.SEE_MORE))
    return lines


def detail_message(category: BotCategory, trends: list[Trend], data_date: date, today: date) -> str:
    header = [html.escape(line) for line in header_lines(data_date, today)]
    emoji, name = textos.CATEGORY_NAMES[category.value]
    title = textos.CATEGORY_LINE.format(emoji=emoji, name=name, total=len(trends))
    head = [*header, "", title]
    if not trends:
        return "\n".join([*head, textos.NO_TRENDS])
    blocks = [_trend_block(trend) for trend in trends[:DETAIL_SIZE]]
    for shown in range(len(blocks), -1, -1):
        lines = [line for block in blocks[:shown] for line in block]
        if shown < len(trends):
            lines.append(textos.MORE_TRENDS.format(count=len(trends) - shown))
        message = "\n".join([*head, *lines])
        if len(message) <= TELEGRAM_LIMIT:
            return message
    return "\n".join(head)
