"""Pygments lexer for metrics in the Prometheus exposition format (```prometheus blocks).

Colors each sample's metric name, labels and value, and the type on ``# TYPE``
lines. The rest of the metadata lines is dimmed as a comment. A ``#`` after a
sample is highlighted as a comment, so examples can be annotated.

Queries keep the ``promql`` name, with the two things the Pygments lexer marks
as errors added to it, the ``@`` modifier and the ``:`` of a subquery.
"""
from pygments.lexer import RegexLexer, bygroups, inherit
from pygments.lexers.promql import PromQLLexer
from pygments.token import Comment, Keyword, Name, Number, Operator, Punctuation, String, Text, Whitespace

_NAME = r"[a-zA-Z_:][a-zA-Z0-9_:]*"
_NUMBER = r"[+-]?(?:Inf\b|NaN\b|(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?)"


class PrometheusLexer(RegexLexer):
    name = "Prometheus metrics"
    aliases = ["prometheus"]
    filenames = []

    tokens = {
        "root": [
            (r"\n", Whitespace),
            # "# HELP" falls into the plain comment rule below. On "# TYPE" only
            # the type itself stands out.
            (rf"^([ \t]*)(# TYPE[ \t]+{_NAME}[ \t]+)([a-z]+)",
             bygroups(Whitespace, Comment.Single, Keyword.Type)),
            (r"^([ \t]*)(#.*)", bygroups(Whitespace, Comment.Single)),
            (rf"^([ \t]*)({_NAME})", bygroups(Whitespace, Name.Function)),
            (r"\{", Punctuation, "labels"),
            (r"#.*", Comment.Single),
            (_NUMBER, Number),
            (r"[ \t]+", Whitespace),
            (r".", Text),
        ],
        "labels": [
            (r"[a-zA-Z_][a-zA-Z0-9_]*", Name.Attribute),
            (r"=", Operator),
            (r'"(?:\\.|[^"\\\n])*"', String.Double),
            (r",", Punctuation),
            (r"\}", Punctuation, "#pop"),
            (r"[ \t]+", Whitespace),
            (r"\n", Whitespace, "#pop"),  # unclosed brace
            (r".", Text),
        ],
    }


class PromQLModifierLexer(PromQLLexer):
    tokens = {
        "root": [(r"@", Operator), inherit],
        "range": [(r":", Punctuation), inherit],  # [1h:1m]
    }
