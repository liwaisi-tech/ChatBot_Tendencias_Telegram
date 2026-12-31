"""Arranque del bot: recibe mensajes de Telegram y responde con las tendencias del día."""

import argparse
import logging
import sys
import time
import urllib.request
from dataclasses import dataclass
from datetime import datetime
from zoneinfo import ZoneInfo

from tendencias_bot import ideas_temas, messages, textos
from tendencias_bot.adapters import telegram
from tendencias_bot.adapters.capture_store import CaptureStore
from tendencias_bot.capture import DB_PATH
from tendencias_bot.config import (
    ENV_PATH,
    BusinessTooLong,
    MissingToken,
    UnsupportedCountry,
    load_business,
    load_country,
    load_token,
)
from tendencias_bot.day_trends import get_day_trends
from tendencias_bot.domain.dates import pick_dates
from tendencias_bot.domain.ideas import pick_ideas
from tendencias_bot.domain.summary import build_summary, category_trends
from tendencias_bot.fechas import DATES
from tendencias_bot.palabras_fuera import BLOCKED_WORDS
from tendencias_bot.temas import TOPICS

BOGOTA = ZoneInfo("America/Bogota")
RETRY_WAIT_SECONDS = 30

logger = logging.getLogger(__name__)


def _current_time(now):
    return (now or (lambda: datetime.now(BOGOTA)))().astimezone(BOGOTA)


def _today(now):
    return _current_time(now).date()


def _is_old(update, started_at):
    return update.date is not None and update.date < started_at


@dataclass(frozen=True)
class Reply:
    text: str
    keyboard: dict | None = None
    html: bool = False


def _summary_reply(text, day_trends, today, country):
    """El resumen; con aviso si el texto no es el botón «Tendencias de hoy»."""
    summary = build_summary(day_trends.trends)
    if messages.is_today_button(text):
        shown = messages.summary_message(summary, day_trends.data_date, today, country)
    else:
        shown = messages.not_found_message(text, summary, day_trends.data_date, today, country)
    return Reply(shown, telegram.categories_keyboard())


def _ideas_reply(text, day_trends, today, country, business):
    """«ideas», con los temas del mensaje; `day_trends` es None si no hay datos."""
    request = ideas_temas.read_topics(text, TOPICS)
    names = [topic.name for topic in request.topics]
    dates = pick_dates(DATES, country, today)
    if day_trends is None:
        shown = messages.ideas_without_data_message(dates, business, today, topic_names=names)
    else:
        topic_ids = [topic.category_ids for topic in request.topics] or None
        ideas = pick_ideas(day_trends.trends, BLOCKED_WORDS, topic_ids)
        shown = messages.ideas_message(
            ideas, dates, business, day_trends.data_date, today, country, topic_names=names
        )
    return Reply(ideas_temas.with_note(shown, request, TOPICS), telegram.remove_keyboard())


def _day_reply(text, day_trends, today, country, business):
    """La respuesta cuando ya hay tendencias del día."""
    if messages.is_see_others(text):
        summary = build_summary(day_trends.trends)
        others = messages.others_message(summary, day_trends.data_date, today, country)
        return Reply(others, telegram.remove_keyboard())
    category = messages.category_for(text)
    if category is not None:
        trends = category_trends(day_trends.trends, category)
        detail = messages.detail_message(category, trends, day_trends.data_date, today, country)
        return Reply(detail, telegram.remove_keyboard(), html=True)
    if ideas_temas.has_ideas_word(text):
        return _ideas_reply(text, day_trends, today, country, business)
    trend = messages.find_trend(text, day_trends.trends)
    if trend is not None:
        detail = messages.trend_detail_message(trend, day_trends.data_date, today, country)
        return Reply(detail, telegram.remove_keyboard(), html=True)
    return _summary_reply(text, day_trends, today, country)


def reply_for(text, store, country, business, open_url, sleep, now):
    """Decide la respuesta: texto, teclado y si va con formato HTML."""
    if text.strip() == "/start":
        return Reply(messages.start_message(country), telegram.today_keyboard())
    if messages.is_cancel(text):
        return Reply(textos.CANCELLED, telegram.remove_keyboard())
    if ideas_temas.is_topics_request(text):
        return Reply(ideas_temas.topics_message(TOPICS), telegram.remove_keyboard())
    if ideas_temas.has_ideas_word(text) and not business:
        return Reply(messages.no_business_message(), telegram.remove_keyboard())
    day_trends = get_day_trends(store, country, open_url, sleep, now)
    today = _today(now)
    if day_trends is None and ideas_temas.has_ideas_word(text):
        return _ideas_reply(text, None, today, country, business)
    if day_trends is None:
        return Reply(messages.no_data_message())
    return _day_reply(text, day_trends, today, country, business)


def handle_update(update, token, store, country, business, open_url, sleep, now):
    """Responde un mensaje con texto; los demás no reciben respuesta."""
    if update.text is None or update.chat_id is None:
        return
    reply = reply_for(update.text, store, country, business, open_url, sleep, now)
    request = telegram.build_send_message_request(
        token, update.chat_id, reply.text, reply.keyboard, reply.html
    )
    telegram.call(request, open_url, sleep)
    day = _today(now).isoformat()
    answered = store.count_answer(day)
    queries, _ = store.day_totals(day)
    logger.info(textos.BOT_DAY_SUMMARY.format(day=day, queries=queries, answered=answered))


def _next_update(token, offset, open_url, sleep):
    """Pide un mensaje nuevo. Devuelve None si no hay o si Telegram falló."""
    try:
        data = telegram.call(telegram.build_get_updates_request(token, offset), open_url, sleep)
    except telegram.TokenRejected:
        raise
    except telegram.TelegramError as error:
        logger.warning(textos.BOT_UPDATE_FAILED.format(error=error))
        sleep(RETRY_WAIT_SECONDS)
        return None
    results = data.get("result") or []
    return telegram.parse_update(results[0]) if results else None


def _handle_safely(update, token, store, country, business, open_url, sleep, now):
    try:
        handle_update(update, token, store, country, business, open_url, sleep, now)
    except telegram.TokenRejected:
        raise
    except telegram.TelegramError as error:
        logger.warning(textos.BOT_UPDATE_FAILED.format(error=error))
    except Exception as error:  # un mensaje con problemas no debe tumbar el bot
        logger.warning(textos.BOT_UPDATE_FAILED.format(error=type(error).__name__))


def run_bot(token, store, country, business, open_url, sleep, now, max_updates=None):
    """Ciclo de mensajes. `max_updates` solo sirve para que las pruebas terminen."""
    telegram.call(telegram.build_get_me_request(token), open_url, sleep)
    started_at = int(_current_time(now).timestamp())
    logger.info(textos.BOT_STARTED)
    offset, received = 0, 0
    while max_updates is None or received < max_updates:
        update = _next_update(token, offset, open_url, sleep)
        if update is None:
            continue
        received += 1
        offset = update.update_id + 1
        if _is_old(update, started_at):
            logger.info(textos.BOT_OLD_MESSAGE_IGNORED)
            continue
        _handle_safely(update, token, store, country, business, open_url, sleep, now)


def _serve(token, country, business, open_url, sleep):
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    store = CaptureStore(DB_PATH)
    try:
        run_bot(token, store, country, business, open_url, sleep, None)
    finally:
        store.close()


def main(env_path=None, argv=(), open_url=urllib.request.urlopen, sleep=time.sleep):
    argparse.ArgumentParser(description=textos.BOT_COMMAND_DESCRIPTION).parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    try:
        path = env_path or ENV_PATH
        token, country, business = load_token(path), load_country(path), load_business(path)
        _serve(token, country, business, open_url, sleep)
    except (MissingToken, UnsupportedCountry, BusinessTooLong, telegram.TelegramError) as error:
        print(error, file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        print(textos.BOT_STOPPED)


if __name__ == "__main__":
    main(argv=sys.argv[1:])
