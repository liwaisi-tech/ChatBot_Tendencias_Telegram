"""«ideas» por temas: detecta la palabra, lee los temas del mensaje y arma las notas."""

import re
from dataclasses import dataclass

from tendencias_bot import textos
from tendencias_bot.messages import normalize
from tendencias_bot.temas import FILLER_WORDS, POLITICS_WORDS

WORD_SEPARATORS = re.compile(r"[\s,]+")
EDGE_SIGNS = re.compile(r"^[\W_]+|[\W_]+$")


@dataclass(frozen=True)
class TopicRequest:
    """Lo que la persona pidió: temas reconocidos, palabras de política y palabras sin reconocer."""

    topics: list
    politics: list
    unknown: list


def _words(text: str) -> list[str]:
    pieces = (EDGE_SIGNS.sub("", piece) for piece in WORD_SEPARATORS.split(normalize(text)))
    return [piece for piece in pieces if piece]


def has_ideas_word(text: str) -> bool:
    """«ideas» o «idea» como palabra completa, en cualquier parte del mensaje."""
    return any(word in (textos.IDEAS_WORD, textos.IDEA_WORD) for word in _words(text))


def is_topics_request(text: str) -> bool:
    """El mensaje es solo «temas», sin importar mayúsculas, espacios ni signos."""
    return _words(text) == [textos.TOPICS_WORD]


def topics_message(table) -> str:
    """La lista de temas que la persona puede pedir, tomada de la tabla."""
    return "\n".join(
        [textos.TOPICS_TITLE, *(topic.name for topic in table), "", textos.TOPICS_EXAMPLE]
    )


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


def _note(request: TopicRequest, table) -> str:
    sentences = []
    if request.politics:
        sentences.append(textos.POLITICS_NOTE)
    if request.unknown:
        sentences.append(textos.UNKNOWN_NOTE.format(words=", ".join(request.unknown)))
    if not sentences:
        return ""
    names = ", ".join(topic.name for topic in table)
    return " ".join([*sentences, textos.TOPICS_LIST_NOTE.format(topics=names)])


def with_note(message: str, request: TopicRequest, table) -> str:
    """El mensaje con la nota de política o de palabras sin reconocer, si hace falta.

    La nota va al final si la persona pidió algún tema, y al inicio si no pidió ninguno.
    """
    note = _note(request, table)
    if not note:
        return message
    return f"{message}\n\n{note}" if request.topics else f"{note}\n\n{message}"
