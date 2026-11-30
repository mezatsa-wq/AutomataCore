# from collections import deque
#
# from coeur.syntax import EPSILON
#
#
# def convertir_afn_en_dictionnaire(afn, alphabet):
#     """
#     Convertit l'objet NFA produit par Thompson en dictionnaire
#     compatible avec coeur.afn_afd.afn_vers_afd.
#
#     L'automate original et ses états ne sont pas modifiés.
#     """
#
#     # 1. Vérification de l'automate
#     if afn is None:
#         raise ValueError("Impossible de convertir un AFN vide.")
#
#     if not hasattr(afn, "start") or not hasattr(afn, "accept"):
#         raise TypeError(
#             "L'automate doit posséder les attributs start et accept."
#         )
#
#     if afn.start is None or afn.accept is None:
#         raise ValueError(
#             "L'AFN doit posséder un état initial et un état final."
#         )
#
#     # 2. Récupération de l'alphabet
#     if hasattr(alphabet, "symbols"):
#         symboles_alphabet = set(alphabet.symbols)
#     else:
#         symboles_alphabet = set(alphabet)
#
#     if not symboles_alphabet:
#         raise ValueError("L'alphabet ne peut pas être vide.")
#
#     if "" in symboles_alphabet or EPSILON in symboles_alphabet:
#         raise ValueError(
#             "L'epsilon ne doit pas être déclaré comme symbole "
#             "ordinaire de l'alphabet."
#         )
#
#     # 3. Attribution des identifiants aux états
#     identifiants = {}
#     file_attente = deque()
#
#     identifiants[afn.start] = 0
#     file_attente.append(afn.start)
#
#     prochain_identifiant = 1
#     transitions = {}
#
#     # 4. Parcours des états de l'AFN
#     while file_attente:
#
#         etat = file_attente.popleft()
#         id_etat = identifiants[etat]
#
#         if not hasattr(etat, "transitions"):
#             raise TypeError(
#                 "Un état ne possède pas d'attribut transitions."
#             )
#
#         for symbole, destinations in etat.transitions.items():
#
#             # Thompson utilise "" pour représenter epsilon.
#             # La déterminisation utilise EPSILON ("ε").
#             etiquette = EPSILON if symbole == "" else symbole
#
#             # Vérification du symbole
#             if (
#                 etiquette != EPSILON
#                 and etiquette not in symboles_alphabet
#             ):
#                 raise ValueError(
#                     f"Le symbole {symbole!r} n'appartient pas "
#                     "à l'alphabet."
#                 )
#
#             # Parcours des états de destination
#             for destination in destinations:
#
#                 if destination not in identifiants:
#                     identifiants[destination] = prochain_identifiant
#                     prochain_identifiant += 1
#                     file_attente.append(destination)
#
#                 id_destination = identifiants[destination]
#
#                 cle = (id_etat, etiquette)
#
#                 if cle not in transitions:
#                     transitions[cle] = set()
#
#                 transitions[cle].add(id_destination)
#
#     # 5. Identification de l'état final
#     if afn.accept not in identifiants:
#         raise ValueError(
#             "L'état final n'est pas accessible depuis l'état initial."
#         )
#
#     etats_finaux = {identifiants[afn.accept]}
#
#     # 6. Construction du dictionnaire final
#     afn_converti = {
#         "alphabet": symboles_alphabet | {EPSILON},
#         "initial": identifiants[afn.start],
#         "finaux": etats_finaux,
#         "transitions": transitions,
#     }
#
#     return afn_converti
from collections import deque

from coeur.syntax import EPSILON


def convertir_afn_en_dictionnaire(afn, alphabet):
    """
    Convertit l'AFN de Thompson (objets State/NFA)
    en dictionnaire compatible avec afn_vers_afd().
    """

    if afn is None:
        raise ValueError("L'AFN fourni est vide.")

    if not hasattr(afn, "start") or not hasattr(afn, "accept"):
        raise TypeError("L'objet fourni n'est pas un AFN valide.")

    if afn.start is None or afn.accept is None:
        raise ValueError("L'AFN doit posséder un état initial et un état final.")

    if hasattr(alphabet, "symbols"):
        symboles_alphabet = set(alphabet.symbols)
    else:
        symboles_alphabet = set(alphabet)

    if not symboles_alphabet:
        raise ValueError("L'alphabet ne peut pas être vide.")

    if "" in symboles_alphabet or EPSILON in symboles_alphabet:
        raise ValueError("L'epsilon ne doit pas appartenir à l'alphabet.")

    identifiants = {afn.start: 0}
    file = deque([afn.start])
    transitions = {}

    while file:
        etat = file.popleft()
        id_etat = identifiants[etat]

        for symbole, destinations in etat.transitions.items():

            etiquette = EPSILON if symbole == "" else symbole

            if etiquette != EPSILON and etiquette not in symboles_alphabet:
                raise ValueError(
                    f"Le symbole {etiquette!r} n'appartient pas à l'alphabet."
                )

            for destination in destinations:

                if destination not in identifiants:
                    identifiants[destination] = len(identifiants)
                    file.append(destination)

                id_destination = identifiants[destination]

                cle = (id_etat, etiquette)

                if cle not in transitions:
                    transitions[cle] = set()

                transitions[cle].add(id_destination)

    if afn.accept not in identifiants:
        raise ValueError("L'état final est inaccessible depuis l'état initial.")

    return {
        "alphabet": symboles_alphabet | {EPSILON},
        "initial": identifiants[afn.start],
        "finaux": {identifiants[afn.accept]},
        "transitions": transitions
    }