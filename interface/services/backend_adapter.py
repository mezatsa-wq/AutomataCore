from collections import deque

from coeur.alphabet import Alphabet
from coeur.analyseur_lexical import Lexer
from coeur.analyseur_syntaxique import Parser
from coeur.AFN import compiler_regex
from coeur.afn_afd import afn_vers_afd
from coeur.reconnaissance import reconnaitre_mot

from interface.services.contracts import (
    AnalysisResult,
    AutomatonResult,
    RecognitionResult,
)

from coeur.adaptateur_afn import (
    convertir_afn_en_dictionnaire,
)

from visualization.graph_generator import (
    generer_image_afn,
    generer_image_afd,
)


# ============================================================
# ALPHABET
# ============================================================

_ALPHABETS_AFN = {}


def lire_alphabet(texte):

    if not isinstance(texte, str):
        raise TypeError("L'alphabet doit être fourni sous forme de texte.")

    symboles = [
        symbole.strip()
        for symbole in texte.split(",")
        if symbole.strip()
    ]

    if not symboles:
        raise ValueError("L'alphabet ne peut pas être vide.")

    if len(symboles) != len(set(symboles)):
        raise ValueError("L'alphabet contient des symboles en double.")

    return symboles


# ============================================================
# ANALYSE
# ============================================================

def analyser_expression(alphabet_texte, expression):

    try:

        symboles = lire_alphabet(alphabet_texte)

        alphabet = Alphabet(symboles)

        lexer = Lexer(expression, alphabet)

        tokens = lexer.tokenize()

        arbre = Parser(tokens).parse()

        return AnalysisResult(
            valid=True,
            tokens=tokens,
            ast=arbre,
            message=(
                "Analyse lexicale et syntaxique réussie.\n"
                f"Alphabet : {symboles}\n"
                f"Expression : {expression}"
            )
        )

    except Exception as erreur:

        return AnalysisResult(
            valid=False,
            tokens=[],
            ast=None,
            message=str(erreur)
        )
# ============================================================
# CONSTRUCTION AFN
# ============================================================

def construire_afn(alphabet_texte, expression):

    symboles = lire_alphabet(alphabet_texte)

    afn = compiler_regex(
        expression,
        symboles,
    )

    if afn is None:
        raise ValueError("Le compilateur n'a produit aucun AFN.")

    if afn.start is None or afn.accept is None:
        raise ValueError("AFN incomplet.")

    # Conserver l'alphabet pour le déterminiseur.
    _ALPHABETS_AFN[id(afn)] = symboles

    # --------------------------------------------------------
    # TRANSITIONS
    # --------------------------------------------------------

    transitions = []

    vus = set()

    file = deque([afn.start])

    while file:

        etat = file.popleft()

        if etat in vus:
            continue

        vus.add(etat)

        for symbole, destinations in etat.transitions.items():

            for destination in destinations:

                transitions.append(
                    {
                        "depart": etat,
                        "symbole": "ε" if symbole == "" else symbole,
                        "arrivee": destination,
                    }
                )

                if destination not in vus:
                    file.append(destination)

    # --------------------------------------------------------
    # IMAGE
    # --------------------------------------------------------

    image_path = generer_image_afn(
        afn,
        nom_fichier="automate_afn_courant",
        regex=expression,
        theme="dark",
    )

    return AutomatonResult(
        automaton=afn,
        transitions=transitions,
        image_path=image_path,
        message="AFN construit avec succès.",
    )


# ============================================================
# CONSTRUCTION AFD
# ============================================================

def construire_afd(afn):

    if afn is None:
        raise ValueError("AFN absent.")

    symboles = _ALPHABETS_AFN.get(id(afn))

    if symboles is None:
        raise ValueError(
            "Alphabet de l'AFN introuvable. "
            "Veuillez reconstruire l'automate."
        )

    # Conversion de l'AFN objet vers le format dictionnaire.
    afn_dictionnaire = convertir_afn_en_dictionnaire(
        afn,
        symboles,
    )

    # Déterminisation.
    afd = afn_vers_afd(afn_dictionnaire)

    if afd is None:
        raise ValueError("La déterminisation a échoué.")

    # --------------------------------------------------------
    # TRANSITIONS
    # --------------------------------------------------------

    transitions = []

    for (depart, symbole), arrivee in afd["transitions"].items():

        transitions.append(
            {
                "depart": depart,
                "symbole": symbole,
                "arrivee": arrivee,
            }
        )

    # --------------------------------------------------------
    # IMAGE
    # --------------------------------------------------------

    image_path = generer_image_afd(
        afd,
        nom_fichier="automate_afd_courant",
        theme="dark",
    )

    return AutomatonResult(
        automaton=afd,
        transitions=transitions,
        image_path=image_path,
        message="AFD construit avec succès.",
    )


# ============================================================
# RECONNAISSANCE AFD
# ============================================================

def reconnaitre_afd(automate, mot):

    if not isinstance(automate, dict):
        raise TypeError("L'AFD doit être un dictionnaire.")

    resultat = reconnaitre_mot(
        automate,
        mot,
    )
    print("image generes",resultat["images"])

    return RecognitionResult(
        accepted=resultat.get("accepte", False),
        trace=resultat.get("parcours", []),
        message=resultat.get("message", ""),
    )


# ============================================================
# RECONNAISSANCE AFN
# ============================================================

def reconnaitre_afn(automate, mot):

    if automate is None:
        raise ValueError("AFN absent.")

    if not hasattr(automate, "start"):
        raise TypeError("Automate AFN invalide.")

    if not isinstance(mot, str):
        raise TypeError("Le mot doit être une chaîne de caractères.")

    # --------------------------------------------------------
    # VÉRIFICATION ALPHABET
    # --------------------------------------------------------

    symboles = _ALPHABETS_AFN.get(id(automate))

    if symboles is None:

        raise ValueError(
            "Alphabet de l'AFN introuvable. "
            "Veuillez reconstruire l'automate."
        )

    for symbole in mot:

        if symbole not in symboles:

            return RecognitionResult(
                accepted=False,
                trace=[],
                message=(
                    f"Le mot '{mot}' contient le symbole "
                    f"'{symbole}' qui ne fait pas partie de l'alphabet."
                ),
            )

    # --------------------------------------------------------
    # RECHERCHE D'UN CHEMIN DANS L'AFN
    #
    # Configuration = (état, position dans le mot)
    #
    # Les epsilon transitions ne consomment aucun caractère.
    # --------------------------------------------------------

    initial = (automate.start, 0)

    queue = deque([initial])

    visited = {initial}

    predecessor = {}

    configuration_finale = None

    while queue:

        configuration = queue.popleft()

        etat, position = configuration

        # ----------------------------------------------------
        # ACCEPTATION
        # ----------------------------------------------------

        if (
            position == len(mot)
            and (
                etat == automate.accept
                or getattr(etat, "is_accept", False)
            )
        ):

            configuration_finale = configuration

            break

        # ----------------------------------------------------
        # TRANSITIONS
        # ----------------------------------------------------

        transitions_etat = getattr(
            etat,
            "transitions",
            {},
        )

        for symbole, destinations in transitions_etat.items():

            # Epsilon : ne consomme pas de symbole.
            if symbole == "":

                nouvelle_position = position

            else:

                # Le mot est actuellement traité caractère par caractère.
                if position >= len(mot):
                    continue

                if symbole != mot[position]:
                    continue

                nouvelle_position = position + 1

            for destination in destinations:

                nouvelle_configuration = (
                    destination,
                    nouvelle_position,
                )

                if nouvelle_configuration in visited:
                    continue

                visited.add(nouvelle_configuration)

                predecessor[nouvelle_configuration] = (
                    configuration,
                    symbole,
                )

                queue.append(nouvelle_configuration)

    # --------------------------------------------------------
    # REJET
    # --------------------------------------------------------

    if configuration_finale is None:

        return RecognitionResult(
            accepted=False,
            trace=[],
            message=(
                f"Le mot '{mot}' ne peut pas être accepté "
                "par cet AFN."
            ),
        )

    # --------------------------------------------------------
    # RECONSTRUCTION DU CHEMIN
    # --------------------------------------------------------

    chemin = []

    courant = configuration_finale

    while courant != initial:

        information = predecessor.get(courant)

        if information is None:
            break

        precedent, symbole = information

        depart = precedent[0]

        arrivee = courant[0]

        chemin.append(
            {
                "position": precedent[1],
                "symbole": "ε" if symbole == "" else symbole,
                "depart": depart,
                "arrivee": arrivee,
            }
        )

        courant = precedent

    chemin.reverse()

    return RecognitionResult(
        accepted=True,
        trace=chemin,
        message=f"Le mot '{mot}' est accepté par l'AFN.",
    )


# ============================================================
# RECONNAISSEUR GLOBAL
# ============================================================

def reconnaitre_automate(automate, mot):

    if isinstance(automate, dict):

        return reconnaitre_afd(
            automate,
            mot,
        )

    return reconnaitre_afn(
        automate,
        mot,
    )


# ============================================================
# ENREGISTREMENT DU BACKEND
# ============================================================

def connecter_algorithmes(service):

    service.register_analyzer(
        analyser_expression
    )

    service.register_thompson_builder(
        construire_afn
    )

    service.register_dfa_builder(
        construire_afd
    )

    service.register_recognizer(
        reconnaitre_automate
    )