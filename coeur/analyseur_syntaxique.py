from coeur.tokens import Token

from coeur.arbre_syntaxique import (
    Symbol,
    CharacterClass,
    Epsilon,
    Union,
    Concat,
    Star,
    Plus,
    Optional,
)


class Parser:
    """
    Analyseur syntaxique.

    Reçoit une liste de tokens provenant du Lexer
    et construit un arbre syntaxique abstrait (AST).
    """

    def __init__(self, tokens):
        self.tokens = tokens
        self.position = 0

    def _current(self):
        """Retourne le token courant ou None."""
        if self.position < len(self.tokens):
            return self.tokens[self.position]
        return None

    def _advance(self):
        """Consomme le token courant et avance."""
        token = self._current()

        if token is not None:
            self.position += 1

        return token

    def _error(self, message):
        """Déclenche une erreur syntaxique avec sa position."""

        token = self._current()

        if token is not None:
            position = token.position

        elif self.tokens:
            position = (
                self.tokens[-1].position
                + len(str(self.tokens[-1].value))
            )

        else:
            position = 0

        raise ValueError(
            f"Erreur syntaxique à la position {position} : {message}"
        )

    def _starts_atom(self):
        """Indique si le token courant peut commencer un atome."""

        token = self._current()

        return (
            token is not None
            and token.kind in {
                "SYMBOL",
                "CHARACTER_CLASS",
                "EPSILON",
                "LEFT_PAREN",
            }
        )

    def parse(self):
        """Point d'entrée de l'analyse syntaxique."""

        if not self.tokens:
            raise ValueError(
                "L'expression régulière ne peut pas être vide."
            )

        tree = self._parse_union()

        if self._current() is not None:
            self._error(
                f"Token inattendu {self._current().value!r}."
            )

        return tree

    def _parse_union(self):
        """
        Analyse les unions.

        Exemple : a|b|c
        """

        node = self._parse_concat()

        while (
            self._current() is not None
            and self._current().kind == "UNION"
        ):

            self._advance()

            if not self._starts_atom():
                self._error(
                    "Une expression est attendue après '|'."
                )

            right = self._parse_concat()

            node = Union(node, right)

        return node

    def _parse_concat(self):
        """
        Analyse les concaténations explicites et implicites.

        Exemples :
            ab
            a.b
            a(b|c)
            [a-b]b
        """

        node = self._parse_repetition()

        while self._current() is not None:

            token = self._current()

            # Concaténation explicite.
            if token.kind == "CONCAT":

                self._advance()

                if not self._starts_atom():
                    self._error(
                        "Une expression est attendue après '.'."
                    )

                right = self._parse_repetition()
                node = Concat(node, right)

            # Concaténation implicite.
            elif self._starts_atom():

                right = self._parse_repetition()
                node = Concat(node, right)

            else:
                break

        return node

    def _parse_repetition(self):
        """
        Analyse les opérateurs de répétition :
        *, + et ?.
        """

        node = self._parse_atom()

        token = self._current()

        if token is not None:

            if token.kind == "STAR":
                self._advance()
                node = Star(node)

            elif token.kind == "PLUS":
                self._advance()
                node = Plus(node)

            elif token.kind == "OPTIONAL":
                self._advance()
                node = Optional(node)

        # Refuser les répétitions successives.
        token = self._current()

        if token is not None and token.kind in {
            "STAR",
            "PLUS",
            "OPTIONAL",
        }:
            self._error(
                "Plusieurs opérateurs de répétition "
                "successifs ne sont pas autorisés."
            )

        return node

    def _parse_atom(self):
        """
        Analyse un atome :
        - symbole ;
        - classe de caractères ;
        - epsilon ;
        - expression parenthésée.
        """

        token = self._current()

        # Vérifier d'abord que le token existe.
        if token is None:
            self._error(
                "Une expression est attendue."
            )

        # Symbole simple.
        if token.kind == "SYMBOL":

            self._advance()
            return Symbol(token.value)

        # Classe de caractères.
        if token.kind == "CHARACTER_CLASS":

            self._advance()

            return CharacterClass(
                frozenset(token.value)
            )

        # Mot vide.
        if token.kind == "EPSILON":

            self._advance()
            return Epsilon()

        # Groupe parenthésé.
        if token.kind == "LEFT_PAREN":

            self._advance()

            if (
                self._current() is not None
                and self._current().kind == "RIGHT_PAREN"
            ):
                self._error(
                    "Les parenthèses ne peuvent pas être vides."
                )

            node = self._parse_union()

            if (
                self._current() is None
                or self._current().kind != "RIGHT_PAREN"
            ):
                self._error(
                    "Parenthèse fermante ')' manquante."
                )

            self._advance()

            return node

        self._error(
            f"Token inattendu {token.value!r}."
        )