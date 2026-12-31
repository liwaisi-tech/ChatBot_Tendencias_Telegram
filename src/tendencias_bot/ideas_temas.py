"""«ideas» por temas: detecta la palabra, lee los temas del mensaje y arma las notas."""

import re
from dataclasses import dataclass

from tendencias_bot import textos
from tendencias_bot.messages import normalize
from tendencias_bot.temas import FILLER_WORDS, POLITICS_WORDS

WORD_SEPARATORS = re.compile(r"[\s,]+")
PUNCTUATION = "¿?¡!.:;"


@dataclass(frozen=True)
class TopicRequest:
    """Lo que la persona pidió: temas reconocidos, palabras de política y palabras sin reconocer."""

    topics: list
    politics: list
    unknown: list


def _words(text: str) -> list[str]:
    pieces = (piece.strip(PUNCTUATION) for piece in WORD_SEPARATORS.split(normalize(text)))
    return [piece for piece in pieces if piece]


def has_ideas_word(text: str) -> bool:
    """«ideas» o «idea» como palabra completa, en cualquier parte del mensaje."""
    return any(word in (textos.IDEAS_WORD, textos.IDEA_WORD) for word in _words(text))


def _add_once(items: list, item) -> None:
    if item not in items:
        items.append(item)


def read_topics(text: str, table) -> TopicRequest:
    """Los temas de `table` que nombra el mensaje, en el orden en que se escribieron."""
    by_word = {word: topic for topic in table for word in topic.words}
    request = TopicRequest([], [], [])
    for word in _words(text):
        if word in FILLER_WORDS:
            continue
        if word in POLITICS_WORDS:
            _add_once(request.politics, word)
        elif word in by_word:
            _add_once(request.topics, by_word[word])
        else:
            _add_once(request.unknown, word)
    return request
