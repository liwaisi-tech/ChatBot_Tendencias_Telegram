"""Mensajes del bot: arman el texto que ve la persona a partir del resumen."""

import unicodedata
from datetime import date

from tendencias_bot import textos
from tendencias_bot.domain.summary import Summary
from tendencias_bot.domain.trend import Trend

TELEGRAM_LIMIT = 4096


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


def is_see_others(text: str) -> bool:
    plain = unicodedata.normalize("NFD", text.strip().lower())
    plain = "".join(char for char in plain if not unicodedata.combining(char))
    return plain == textos.SEE_OTHERS
