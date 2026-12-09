"""Filtro de tema: só Flutter/Dart. Palavras-chave + sinal opcional de similaridade com o corpus."""
import re

from gateway.config import get_settings

_KEYWORDS = re.compile(
    r"\b(flutter|dart|dartpad|widgets?|stateless\w*|stateful\w*|setstate|pubspec|buildcontext|build context"
    r"|riverpod|provider|bloc|cubit|navigator|futurebuilder|streambuilder|listview|gridview|gradle|cupertino|scaffold|pub\.dev|isolates?|hot reload|hot restart|material app|materialapp)\b",
    re.IGNORECASE,
)


def is_on_topic(question: str, similarity: float | None = None) -> bool:
    if _KEYWORDS.search(question):
        return True
    return similarity is not None and similarity >= get_settings().topic_min_similarity
