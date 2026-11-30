# 1. Les petites briques de base pour l'automate
class State:
    def __init__(self, is_accept=False):
        self.is_accept = is_accept
        self.transitions = {}  # Ex: {'a': [etat2], '': [etat3]}

    def add_transition(self, symbol, state):
        if symbol not in self.transitions:
            self.transitions[symbol] = []
        self.transitions[symbol].append(state)

    def __str__(self):
        return f"q{self.transitions}"
    def __repr__(self):
        return f"q{self.transitions}"


class NFA:
    def __init__(self, start, accept):
        self.start = start  # État de début du fragment
        self.accept = accept  # État de fin du fragment


# 2. Étape 1 : Ajouter les points de concaténation cachés (ex: "ab" devient "a.b")
def inserer_concatenation(regex, alphabet):
    alph_set = set(alphabet)
    output = []

    for i in range(len(regex)):
        c1 = regex[i]
        output.append(c1)

        if i + 1 < len(regex):
            c2 = regex[i + 1]
            # Si un caractère valide ou ')' est suivi d'un caractère valide ou '(', on ajoute '.'
            c1_est_fin = (c1 in alph_set) or (c1 == '*') or (c1 == ')')
            c2_est_debut = (c2 in alph_set) or (c2 == '(')

            if c1_est_fin and c2_est_debut:
                output.append('.')

    return "".join(output)


# 3. Étape 2 : Transformer l'expression en notation postfixée (Shunting-Yard)
def infixe_vers_postfixe(regex, alphabet):
    regex_formatee = inserer_concatenation(regex, alphabet)
    priorite = {'*': 3, '.': 2, '|': 1}
    output = []
    pile = []

    for char in regex_formatee:
        if char in alphabet:
            output.append(char)
        elif char == '(':
            pile.append(char)
        elif char == ')':
            while pile and pile[-1] != '(':
                output.append(pile.pop())
            if pile and pile[-1] == '(':
                pile.pop()
        elif char in priorite:
            while (pile and pile[-1] != '(' and
                   pile[-1] in priorite and
                   priorite[pile[-1]] >= priorite[char]):
                output.append(pile.pop())
            pile.append(char)

    while pile:
        output.append(pile.pop())

    return "".join(output)


# 4. Étape 3 : La fonction principale qui construit l'AFN (Algorithme de Thompson)
def compiler_regex(regex, alphabet):
    """
    Prend une expression régulière et un alphabet,
    et retourne l'Objet NFA (Automate Fini Non Déterministe) associé.
    """
    postfixe = infixe_vers_postfixe(regex, alphabet)
    pile = []

    for char in postfixe:
        if char == '.':  # Concaténation
            nfa2 = pile.pop()
            nfa1 = pile.pop()

            nfa1.accept.is_accept = False
            nfa1.accept.add_transition('', nfa2.start)
            pile.append(NFA(nfa1.start, nfa2.accept))

        elif char == '|':  # Union (OU)
            nfa2 = pile.pop()
            nfa1 = pile.pop()

            start = State()
            accept = State(is_accept=True)

            start.add_transition('', nfa1.start)
            start.add_transition('', nfa2.start)
            nfa1.accept.is_accept = False
            nfa2.accept.is_accept = False
            nfa1.accept.add_transition('', accept)
            nfa2.accept.add_transition('', accept)

            pile.append(NFA(start, accept))

        elif char == '*':  # Étoile de Kleene (*)
            nfa = pile.pop()

            start = State()
            accept = State(is_accept=True)

            start.add_transition('', nfa.start)
            start.add_transition('', accept)
            nfa.accept.is_accept = False
            nfa.accept.add_transition('', nfa.start)
            nfa.accept.add_transition('', accept)

            pile.append(NFA(start, accept))

        else:  # Caractère simple de l'alphabet
            start = State()
            accept = State(is_accept=True)
            start.add_transition(char, accept)
            pile.append(NFA(start, accept))

    return pile.pop() if pile else None


from coeur.alphabet import Alphabet
from coeur.analyseur_lexical import Lexer
from coeur.analyseur_syntaxique import Parser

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


# class State:
#     """Un état de l'automate fini non déterministe."""
#
#     def __init__(self, is_accept=False):
#         self.is_accept = is_accept
#         self.transitions = {}
#
#     def add_transition(self, symbol, state):
#         if symbol not in self.transitions:
#             self.transitions[symbol] = []
#
#         self.transitions[symbol].append(state)
#
#
# class NFA:
#     """Automate fini non déterministe."""
#
#     def __init__(self, start, accept):
#         self.start = start
#         self.accept = accept
#
#
# def _creer_fragment_symbole(symbole):
#     """Construit un fragment représentant un symbole."""
#
#     start = State()
#     accept = State(is_accept=True)
#
#     start.add_transition(symbole, accept)
#
#     return NFA(start, accept)
#
#
# def _creer_fragment_epsilon():
#     """Construit un fragment qui accepte le mot vide."""
#
#     start = State()
#     accept = State(is_accept=True)
#
#     # Dans la représentation originale de Thompson,
#     # la chaîne vide représente une transition epsilon.
#     start.add_transition("", accept)
#
#     return NFA(start, accept)
#
#
# def _compiler_arbre(noeud):
#     """
#     Construit récursivement un AFN à partir de l'arbre syntaxique.
#
#     Les classes State et NFA ainsi que les transitions epsilon
#     sous forme de chaîne vide sont conservées.
#     """
#
#     # 1. Symbole simple ou composé
#     if isinstance(noeud, Symbol):
#         return _creer_fragment_symbole(noeud.value)
#
#     # 2. Classe de caractères
#     if isinstance(noeud, CharacterClass):
#         if not noeud.symbols:
#             raise ValueError("Une classe de caractères ne peut pas être vide.")
#
#         start = State()
#         accept = State(is_accept=True)
#
#         for symbole in sorted(noeud.symbols):
#             start.add_transition(symbole, accept)
#
#         return NFA(start, accept)
#
#     # 3. Epsilon
#     if isinstance(noeud, Epsilon):
#         return _creer_fragment_epsilon()
#
#     # 4. Union : gauche | droite
#     if isinstance(noeud, Union):
#         gauche = _compiler_arbre(noeud.left)
#         droite = _compiler_arbre(noeud.right)
#
#         start = State()
#         accept = State(is_accept=True)
#
#         start.add_transition("", gauche.start)
#         start.add_transition("", droite.start)
#
#         gauche.accept.is_accept = False
#         droite.accept.is_accept = False
#
#         gauche.accept.add_transition("", accept)
#         droite.accept.add_transition("", accept)
#
#         return NFA(start, accept)
#
#     # 5. Concaténation : gauche puis droite
#     if isinstance(noeud, Concat):
#         gauche = _compiler_arbre(noeud.left)
#         droite = _compiler_arbre(noeud.right)
#
#         gauche.accept.is_accept = False
#         gauche.accept.add_transition("", droite.start)
#
#         return NFA(gauche.start, droite.accept)
#
#     # 6. Étoile : zéro ou plusieurs répétitions
#     if isinstance(noeud, Star):
#         fragment = _compiler_arbre(noeud.operand)
#
#         start = State()
#         accept = State(is_accept=True)
#
#         start.add_transition("", fragment.start)
#         start.add_transition("", accept)
#
#         fragment.accept.is_accept = False
#         fragment.accept.add_transition("", fragment.start)
#         fragment.accept.add_transition("", accept)
#
#         return NFA(start, accept)
#
#     # 7. Plus : une ou plusieurs répétitions
#     if isinstance(noeud, Plus):
#         fragment = _compiler_arbre(noeud.operand)
#
#         start = State()
#         accept = State(is_accept=True)
#
#         start.add_transition("", fragment.start)
#
#         fragment.accept.is_accept = False
#         fragment.accept.add_transition("", fragment.start)
#         fragment.accept.add_transition("", accept)
#
#         return NFA(start, accept)
#
#     # 8. Optionnel : zéro ou une occurrence
#     if isinstance(noeud, Optional):
#         fragment = _compiler_arbre(noeud.operand)
#
#         start = State()
#         accept = State(is_accept=True)
#
#         start.add_transition("", fragment.start)
#         start.add_transition("", accept)
#
#         fragment.accept.is_accept = False
#         fragment.accept.add_transition("", accept)
#
#         return NFA(start, accept)
#
#     raise TypeError(
#         f"Type de nœud syntaxique non pris en charge : {type(noeud).__name__}"
#     )
#
#
# def compiler_regex(regex, alphabet):
#     """
#     Compile une expression régulière en AFN par la méthode de Thompson.
#
#     Pipeline :
#         Expression -> Lexer -> Tokens -> Parser -> Arbre -> AFN
#     """
#
#     if not isinstance(regex, str):
#         raise TypeError("L'expression régulière doit être une chaîne.")
#
#     # Accepte aussi bien Alphabet que set, list ou tuple.
#     if not isinstance(alphabet, Alphabet):
#         alphabet = Alphabet(alphabet)
#
#     # Analyse lexicale
#     lexer = Lexer(regex, alphabet)
#     tokens = lexer.tokenize()
#
#     # Analyse syntaxique
#     parser = Parser(tokens)
#     arbre = parser.parse()
#
#     # Construction de Thompson à partir de l'arbre
#     return _compiler_arbre(arbre)