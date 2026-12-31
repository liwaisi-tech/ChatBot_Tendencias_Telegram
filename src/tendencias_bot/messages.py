"""Mensajes del bot: arman el texto que ve la persona a partir del resumen."""

import html
import unicodedata
import urllib.parse
from collections.abc import Sequence
from datetime import date

from tendencias_bot import textos
from tendencias_bot.domain.categories import BotCategory, classify
from tendencias_bot.domain.dates import UpcomingDate
from tendencias_bot.domain.summary import SHOWN_CATEGORIES, Summary, sort_by_volume
from tendencias_bot.domain.trend import Headline, Trend

TELEGRAM_LIMIT = 4096
DETAIL_SIZE = 10
NOT_FOUND_TEXT_SIZE = 60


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


def _term_with_volume(trend: Trend) -> str:
    if trend.volume is None:
        return trend.term
    return f"{trend.term} ({format_volume(trend.volume)})"


def trend_line(trend: Trend) -> str:
    return f"• {_term_with_volume(trend)}"


def country_name(country: str) -> str:
    return textos.COUNTRY_NAMES[country]


def header_lines(data_date: date, today: date, country: str) -> list[str]:
    lines = [textos.DATE_LINE.format(country=country_name(country), date=format_date(data_date))]
    if data_date != today:
        lines.insert(0, textos.STALE_NOTICE.format(date=format_date(data_date)))
    return lines


def summary_message(summary: Summary, data_date: date, today: date, country: str) -> str:
    lines = header_lines(data_date, today, country)
    for item in summary.categories:
        emoji, name = textos.CATEGORY_NAMES[item.category.value]
        lines += ["", textos.CATEGORY_LINE.format(emoji=emoji, name=name, total=item.total)]
        lines += [trend_line(trend) for trend in item.top] or [textos.NO_TRENDS]
    if summary.others:
        lines += ["", textos.OTHERS_LINE.format(total=len(summary.others))]
    lines += ["", textos.DETAIL_INVITE]
    return "\n".join(lines)


def others_message(summary: Summary, data_date: date, today: date, country: str) -> str:
    header = "\n".join(header_lines(data_date, today, country))
    if not summary.others:
        return f"{header}\n\n{textos.NO_OTHERS}"
    lines = [trend_line(trend) for trend in summary.others]
    for shown in range(len(lines), -1, -1):
        body = lines[:shown]
        if shown < len(lines):
            body.append(textos.MORE_TRENDS.format(count=len(lines) - shown))
        message = "\n".join([header, "", *body, "", textos.TREND_INVITE])
        if len(message) <= TELEGRAM_LIMIT:
            return message
    return header


def _idea_emoji(trend: Trend) -> str:
    category = classify(trend)
    if category == BotCategory.OTHERS:
        return textos.IDEAS_OTHERS_EMOJI
    return textos.CATEGORY_NAMES[category.value][0]


def _when(days: int) -> str:
    if days == 0:
        return textos.WHEN_TODAY
    if days == 1:
        return textos.WHEN_TOMORROW
    return textos.WHEN_DAYS.format(days=days)


def _date_line(number: int, item: UpcomingDate, today: date) -> str:
    return textos.DATE_LINE_IDEAS.format(
        number=number,
        day=item.date.day,
        month=textos.MONTHS_SHORT[item.date.month - 1],
        name=item.name,
        when=_when((item.date - today).days),
    )


def _dates_section(dates: list[UpcomingDate], today: date) -> list[str]:
    lines = [_date_line(number, item, today) for number, item in enumerate(dates, start=1)]
    return [textos.DATES_TITLE, *(lines or [textos.NO_DATES])]


def _trends_section(trends: list[Trend], empty: str) -> list[str]:
    lines = [
        textos.IDEAS_LINE.format(
            number=number, emoji=_idea_emoji(trend), trend=_term_with_volume(trend)
        )
        for number, trend in enumerate(trends, start=1)
    ]
    return [textos.TRENDS_TITLE, *(lines or [empty])]


def _business_lines(business: str, topic_names: Sequence[str]) -> list[str]:
    lines = [textos.BUSINESS_LINE.format(business=business)]
    if topic_names:
        lines.append(textos.TOPICS_LINE.format(topics=", ".join(topic_names)))
    return lines


def ideas_message(
    trends: list[Trend],
    dates: list[UpcomingDate],
    business: str,
    data_date: date,
    today: date,
    country: str,
    *,
    topic_names: Sequence[str] = (),
) -> str:
    empty = textos.NO_IDEAS
    if topic_names:
        empty = textos.NO_TOPIC_IDEAS.format(topics=", ".join(topic_names))
    lines = [
        *header_lines(data_date, today, country),
        *_business_lines(business, topic_names),
        "",
        *_dates_section(dates, today),
        "",
        *_trends_section(trends, empty),
    ]
    return "\n".join(lines)


def ideas_without_data_message(
    dates: list[UpcomingDate], business: str, today: date, *, topic_names: Sequence[str] = ()
) -> str:
    lines = [
        *_business_lines(business, topic_names),
        "",
        *_dates_section(dates, today),
        "",
        textos.TRENDS_TITLE,
        textos.NO_DATA,
    ]
    return "\n".join(lines)


def no_business_message() -> str:
    return textos.NO_BUSINESS


def no_data_message() -> str:
    return textos.NO_DATA


def start_message(country: str) -> str:
    return textos.START.format(country=country_name(country))


def normalize(text: str) -> str:
    """Minúsculas, sin acentos y sin emojis ni símbolos al inicio."""
    decomposed = unicodedata.normalize("NFD", text.strip().lower())
    plain = "".join(char for char in decomposed if not unicodedata.combining(char))
    start = next((index for index, char in enumerate(plain) if char.isalnum()), len(plain))
    return plain[start:].strip()


def is_see_others(text: str) -> bool:
    return normalize(text) == textos.SEE_OTHERS


def is_today_button(text: str) -> bool:
    return normalize(text) == normalize(textos.TODAY_BUTTON)


def is_ideas(text: str) -> bool:
    return normalize(text) in (textos.IDEAS_WORD, normalize(textos.IDEAS_BUTTON))


def is_cancel(text: str) -> bool:
    return normalize(text) == textos.CANCEL_WORD


def _category_names() -> dict[str, BotCategory]:
    names = {}
    for category in SHOWN_CATEGORIES:
        full_name = normalize(textos.CATEGORY_NAMES[category.value][1])
        names[full_name] = category
        names[full_name.split()[0]] = category
    return names


def category_for(text: str) -> BotCategory | None:
    return _category_names().get(normalize(text))


def headline_line(headline: Headline) -> str:
    title = headline.title
    if headline.source and title.endswith(f" | {headline.source}"):
        title = title[: -len(f" | {headline.source}")]
    if not headline.source:
        return textos.HEADLINE_LINE_NO_SOURCE.format(title=html.escape(title))
    return textos.HEADLINE_LINE.format(
        title=html.escape(title), source=html.escape(headline.source)
    )


def news_url(term: str, country: str) -> str:
    query = urllib.parse.quote_plus(term)
    return textos.NEWS_SEARCH_URL.format(query=query, country=country)


def _trend_block(trend: Trend, country: str) -> list[str]:
    lines = [html.escape(trend_line(trend))]
    if trend.headlines:
        lines.append(headline_line(trend.headlines[0]))
    link = html.escape(news_url(trend.term, country))
    lines.append(textos.SEE_MORE_LINK.format(url=link, text=textos.SEE_MORE))
    return lines


def detail_message(
    category: BotCategory, trends: list[Trend], data_date: date, today: date, country: str
) -> str:
    header = [html.escape(line) for line in header_lines(data_date, today, country)]
    emoji, name = textos.CATEGORY_NAMES[category.value]
    title = textos.CATEGORY_LINE.format(emoji=emoji, name=name, total=len(trends))
    head = [*header, "", title]
    if not trends:
        return "\n".join([*head, textos.NO_TRENDS])
    blocks = [_trend_block(trend, country) for trend in trends[:DETAIL_SIZE]]
    for shown in range(len(blocks), -1, -1):
        lines = [line for block in blocks[:shown] for line in block]
        if shown < len(trends):
            lines.append(textos.MORE_TRENDS.format(count=len(trends) - shown))
        message = "\n".join([*head, *lines])
        if len(message) <= TELEGRAM_LIMIT:
            return message
    return "\n".join(head)


def find_trend(text: str, trends) -> Trend | None:
    """La tendencia cuyo nombre normalizado es igual al texto; si hay varias, la de más volumen."""
    wanted = normalize(text)
    matches = [trend for trend in trends if normalize(trend.term) == wanted]
    return sort_by_volume(matches)[0] if matches else None


def trend_detail_message(trend: Trend, data_date: date, today: date, country: str) -> str:
    header = [html.escape(line) for line in header_lines(data_date, today, country)]
    return "\n".join([*header, "", *_trend_block(trend, country)])


def not_found_message(
    text: str, summary: Summary, data_date: date, today: date, country: str
) -> str:
    shown = text.strip()
    if len(shown) > NOT_FOUND_TEXT_SIZE:
        shown = shown[:NOT_FOUND_TEXT_SIZE] + "…"
    notice = textos.NOT_FOUND.format(text=shown)
    return f"{notice}\n\n{summary_message(summary, data_date, today, country)}"
