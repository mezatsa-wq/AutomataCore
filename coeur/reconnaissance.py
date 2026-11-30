"""#Fermeture epsilon
def epsilon_closure(self, states):
    closure = set(states)
    stack = list(states)

    while stack:
        state = stack.pop()

        for symbols, destination in self.transition[state]:
            if symbols is None and destination not in closure:
                closure.add(destination)

                stack.append(destination)
                return closure


# FONCTION MOVE
def move(self, states, char):
    result = set()

    for state in states:
        for symbols, destination in self.trasition[state]:

            result.add(destination)
            return result

# Reconnaissance

def recognize(self, word,start,final):
    #Vérification de l'alphabet
    for char in word:

        if char not in word:

            if char not in self.alphabet:
                raise ValueError(f"{char!r} n'appartient pas à l'aphabet.")

            #Fermeture initiale
            current_states = self.epsilon_closure({start})

            # Lecture du mot
            for char in word:

                current_states = self.move(current_states, char)
                current_states = self.epsilon_closure(current_states)

                if not current_states:
                    return False
                # Verification finale
                return final in current_states


# FONCTION PRINCIPALE DE RECONNAISSANCE

def recognize_word(expression, word, alphabet):
    parser = Parser(expression, alphabet)
    syntax_tree = parser.parse()

    automaton = Automaton(alphabet)

    start, final = automaton.build(syntax_tree)
    return automaton.recognize(word, start, final)"""
from graphviz import Digraph
from pathlib import Path


def reconnaitre_mot(afd, mot):

    # ==================================================
    # 1. RÉCUPÉRATION DES INFORMATIONS
    # ==================================================

    alphabet = set(afd["alphabet"])
    initial = afd["initial"]
    finaux = set(afd["finaux"])
    transitions = dict(afd["transitions"])

    # Vérification des symboles du mot
    for symbole in mot:
        if symbole not in alphabet:
            return {
                "statut": "ERREUR_ALPHABET",
                "accepte": False,
                "message": f"Symbole interdit : {symbole}",
                "afd_minimal": None,
                "parcours": [],
                "images": []
            }

    # ==================================================
    # 2. RECONNAISSANCE SUR L'AFD INITIAL
    # ==================================================

    etat_courant = initial

    for symbole in mot:

        cle = (etat_courant, symbole)

        if cle not in transitions:
            return {
                "statut": "REJETE",
                "accepte": False,
                "message": "Transition inexistante",
                "afd_minimal": None,
                "parcours": [],
                "images": []
            }

        etat_courant = transitions[cle]

    if etat_courant not in finaux:
        return {
            "statut": "REJETE",
            "accepte": False,
            "message": "Mot non reconnu",
            "afd_minimal": None,
            "parcours": [],
            "images": []
        }

    # ==================================================
    # 3. RÉCUPÉRATION DES ÉTATS DE L'AFD
    # ==================================================

    # Les états sont des frozenset d'objets State.
    # Nous les conservons tels quels.

    etats = {initial}

    for (depart, symbole), arrivee in transitions.items():
        etats.add(depart)
        etats.add(arrivee)

    etats.update(finaux)

    # ==================================================
    # 4. COMPLÉTION DE L'AFD
    # ==================================================

    manque = any(
        (etat, symbole) not in transitions
        for etat in etats
        for symbole in alphabet
    )

    if manque:

        # Un état puits distinct des frozenset existants
        puits = object()

        etats.add(puits)

        for symbole in alphabet:
            transitions[(puits, symbole)] = puits

        for etat in etats:
            for symbole in alphabet:
                if (etat, symbole) not in transitions:
                    transitions[(etat, symbole)] = puits

    # ==================================================
    # 5. SUPPRESSION DES ÉTATS INACCESSIBLES
    # ==================================================

    accessibles = {initial}
    attente = [initial]

    while attente:

        etat = attente.pop()

        for symbole in alphabet:

            suivant = transitions[(etat, symbole)]

            if suivant not in accessibles:
                accessibles.add(suivant)
                attente.append(suivant)

    etats = accessibles
    finaux = finaux & etats

    # ==================================================
    # 6. MINIMISATION PAR RAFFINEMENT
    # ==================================================

    partitions = []

    if finaux:
        partitions.append(finaux)

    non_finaux = etats - finaux

    if non_finaux:
        partitions.append(non_finaux)

    symboles = sorted(alphabet)

    while True:

        nouvelles_partitions = []

        for groupe in partitions:

            sous_groupes = {}

            for etat in groupe:

                signature = tuple(
                    next(
                        i
                        for i, bloc in enumerate(partitions)
                        if transitions[(etat, symbole)] in bloc
                    )
                    for symbole in symboles
                )

                sous_groupes.setdefault(
                    signature, set()
                ).add(etat)

            nouvelles_partitions.extend(
                sous_groupes.values()
            )

        if len(nouvelles_partitions) == len(partitions):
            partitions = nouvelles_partitions
            break

        partitions = nouvelles_partitions

    # ==================================================
    # 7. CONSTRUCTION DE L'AFD MINIMAL
    # ==================================================

    correspondance = {}

    # On place le groupe initial en premier.
    partitions.sort(
        key=lambda groupe: 0 if initial in groupe else 1
    )

    for i, groupe in enumerate(partitions):
        for etat in groupe:
            correspondance[etat] = f"D{i}"

    nouveaux_etats = set(correspondance.values())
    nouvel_initial = correspondance[initial]

    nouveaux_finaux = {
        correspondance[etat]
        for etat in finaux
    }

    nouvelles_transitions = {}

    for groupe in partitions:

        representant = next(iter(groupe))
        depart = correspondance[representant]

        for symbole in symboles:

            arrivee = transitions[(representant, symbole)]

            nouvelles_transitions[(depart, symbole)] = (
                correspondance[arrivee]
            )

    afd_minimal = {
        "etats": nouveaux_etats,
        "alphabet": alphabet,
        "initial": nouvel_initial,
        "finaux": nouveaux_finaux,
        "transitions": nouvelles_transitions
    }

    # ==================================================
    # 8. RECONNAISSANCE SUR L'AFD MINIMAL
    # ==================================================

    etat_courant = nouvel_initial
    parcours = []

    for position, symbole in enumerate(mot):

        nouvel_etat = nouvelles_transitions[
            (etat_courant, symbole)
        ]

        parcours.append({
            "position": position,
            "symbole": symbole,
            "depart": etat_courant,
            "arrivee": nouvel_etat
        })

        etat_courant = nouvel_etat

    accepte = etat_courant in nouveaux_finaux

    # ==================================================
    # 9. COLORATION AVEC GRAPHVIZ
    # ==================================================

    dossier = Path("animation_afd")
    dossier.mkdir(parents=True, exist_ok=True)

    images = []
    etats_visites = set()

    for numero in range(len(parcours) + 2):

        graphe = Digraph(
            name=f"etape_{numero}",
            format="png"
        )

        graphe.attr(rankdir="LR")

        if numero == 0:

            actif = nouvel_initial
            transition_active = None

        elif numero <= len(parcours):

            etape = parcours[numero - 1]

            etats_visites.add(etape["depart"])

            actif = etape["arrivee"]

            transition_active = (
                etape["depart"],
                etape["symbole"],
                etape["arrivee"]
            )

        else:

            actif = etat_courant
            transition_active = None

        # ----------------------------------------------
        # DESSIN ET COLORATION DES ÉTATS
        # ----------------------------------------------

        for etat in sorted(nouveaux_etats):

            couleur = "white"

            if etat in etats_visites:
                couleur = "yellow"

            if etat == actif:
                couleur = "lightblue"

            if numero == len(parcours) + 1 and etat == actif:
                couleur = "lightgreen" if accepte else "red"

            forme = (
                "doublecircle"
                if etat in nouveaux_finaux
                else "circle"
            )

            graphe.node(
                etat,
                shape=forme,
                style="filled",
                fillcolor=couleur
            )

        # Flèche initiale
        graphe.node("debut", shape="point")
        graphe.edge("debut", nouvel_initial)

        # ----------------------------------------------
        # DESSIN ET COLORATION DES TRANSITIONS
        # ----------------------------------------------

        for (depart, symbole), arrivee in sorted(
            nouvelles_transitions.items()
        ):

            transition = (depart, symbole, arrivee)

            couleur = (
                "blue"
                if transition == transition_active
                else "black"
            )

            graphe.edge(
                depart,
                arrivee,
                label=str(symbole),
                color=couleur,
                penwidth="3" if couleur == "blue" else "1"
            )

        # Génération de l'image
        chemin = graphe.render(
            filename=f"etape_{numero}",
            directory=str(dossier),
            cleanup=True
        )

        images.append(chemin)

    # ==================================================
    # 10. RETOUR DU RÉSULTAT
    # ==================================================

    return {
        "statut": "ACCEPTE",
        "accepte": True,
        "message": "Mot reconnu",
        "afd_minimal": afd_minimal,
        "parcours": parcours,
        "images": images
    }
# def reconnaitre_mot(afd, mot):
#
#     alphabet = afd["alphabet"]
#     transitions = afd["transitions"]
#     etat_initial = afd["initial"]
#     etats_finaux = afd["finaux"]
#
#     # Vérification de l'alphabet
#     for symbole in mot:
#         if symbole not in alphabet:
#             return {
#                 "statut": "ERREUR_ALPHABET",
#                 "accepte": False,
#                 "message": f"Symbole interdit : {symbole}",
#                 "parcours": []
#             }
#
#     # Initialisation
#     etat_courant = etat_initial
#
#     parcours = []
#
#     # Lecture du mot
#     for position, symbole in enumerate(mot):
#
#         cle = (etat_courant, symbole)
#
#         # Vérification de la transition
#         if cle not in transitions:
#             return {
#                 "statut": "REJETE",
#                 "accepte": False,
#                 "message": "Transition inexistante",
#                 "parcours": parcours
#             }
#
#         nouvel_etat = transitions[cle]
#
#         # Enregistrement de la transition
#         parcours.append({
#             "position": position,
#             "symbole": symbole,
#             "depart": etat_courant,
#             "arrivee": nouvel_etat
#         })
#
#         # Mise à jour de l'état courant
#         etat_courant = nouvel_etat
#
#     # Vérification finale
#     accepte = etat_courant in etats_finaux
#
#     return {
#         "statut": "ACCEPTE" if accepte else "REJETE",
#         "accepte": accepte,
#         "etat_final": etat_courant,
#         "parcours": parcours
#      }
# from graphviz import Digraph
#
# def afficher_afd(afd, etat_actif=None,
#                  etats_visites=None,
#                  transition_active=None):
#
#     if etats_visites is None:
#         etats_visites = set()
#
#     graphe = Digraph()
#
#     # Création des états
#     for etat in afd["etats"]:
#
#         couleur = "white"
#
#         if etat in etats_visites:
#             couleur = "yellow"
#
#         if etat == etat_actif:
#             couleur = "lightblue"
#
#         forme = (
#             "doublecircle"
#             if etat in afd["finaux"]
#             else "circle"
#         )
#
#         graphe.node(
#             etat,
#             shape=forme,
#             style="filled",
#             fillcolor=couleur
#         )
#
#     # Création des transitions
#     for (depart, symbole), arrivee in afd["transitions"].items():
#
#         couleur = "black"
#
#         if transition_active == (depart, symbole, arrivee):
#             couleur = "blue"
#
#         graphe.edge(
#             depart,
#             arrivee,
#             label=symbole,
#             color=couleur
#         )
#
#     return graphe

# from graphviz import Digraph
#
#
# def afficher_afd(
#     afd,
#     etat_actif=None,
#     etats_visites=None,
#     transition_active=None
# ):
#     etats_visites = etats_visites or set()
#
#     transitions = afd["transitions"]
#     initial = afd["initial"]
#     finaux = afd["finaux"]
#
#     etats = {initial}
#
#     for (depart, symbole), arrivee in transitions.items():
#         etats.add(depart)
#         etats.add(arrivee)
#
#     graphe = Digraph(format="png")
#
#     graphe.attr(rankdir="LR")
#
#     noms = {etat: f"Q{i}" for i, etat in enumerate(etats)}
#
#     graphe.node(
#         "depart",
#         label="",
#         shape="point"
#     )
#
#     graphe.edge("depart", noms[initial])
#
#     for etat in etats:
#
#         couleur = "#FFFFFF"
#
#         if etat in etats_visites:
#             couleur = "#BBF7D0"
#
#         if etat == etat_actif:
#             couleur = "#BFDBFE"
#
#         if etat in finaux:
#             couleur = "#DDD6FE"
#
#         graphe.node(
#             noms[etat],
#             shape="doublecircle" if etat in finaux else "circle",
#             style="filled",
#             fillcolor=couleur
#         )
#
#     for (depart, symbole), arrivee in transitions.items():
#
#         couleur = "#64748B"
#
#         if transition_active == (depart, symbole, arrivee):
#             couleur = "#16A34A"
#
#         graphe.edge(
#             noms[depart],
#             noms[arrivee],
#             label=str(symbole),
#             color=couleur
#         )
#
#     return graphe
# def segmenter_mot(mot, alphabet):
#     """
#     Découpe un mot en symboles de l'alphabet.
#
#     Si plusieurs découpages sont possibles, la fonction retourne None.
#     Si aucun découpage n'est possible, elle retourne [].
#     """
#
#     if isinstance(mot, (list, tuple)):
#         symboles = list(mot)
#
#         if all(symbole in alphabet for symbole in symboles):
#             return symboles
#
#         return []
#
#     if not isinstance(mot, str):
#         raise TypeError("Le mot doit être une chaîne ou une liste de symboles.")
#
#     # dp[i] contient au maximum deux découpages du préfixe mot[:i].
#     dp = [[] for _ in range(len(mot) + 1)]
#     dp[0] = [()]
#
#     # Les symboles les plus longs sont examinés en premier.
#     symboles_alphabet = sorted(alphabet, key=len, reverse=True)
#
#     for position in range(len(mot)):
#         if not dp[position]:
#             continue
#
#         for symbole in symboles_alphabet:
#             if mot.startswith(symbole, position):
#                 fin = position + len(symbole)
#
#                 for chemin in dp[position]:
#                     nouveau_chemin = chemin + (symbole,)
#
#                     if nouveau_chemin not in dp[fin]:
#                         dp[fin].append(nouveau_chemin)
#
#                     # Deux possibilités suffisent pour détecter l'ambiguïté.
#                     if len(dp[fin]) >= 2:
#                         break
#
#             if len(dp[position + len(symbole)]) >= 2 if mot.startswith(symbole, position) else False:
#                 continue
#
#     solutions = dp[len(mot)]
#
#     if not solutions:
#         return []
#
#     if len(solutions) > 1:
#         return None
#
#     return list(solutions[0])


# def reconnaitre_mot(afd, mot):
#     """
#     Vérifie si un mot est accepté par un AFD.
#
#     mot peut être :
#       - une chaîne, par exemple "abba" ;
#       - une liste de symboles, par exemple ["ab", "a", "bonjour"].
#     """
#
#     alphabet = afd["alphabet"]
#     transitions = afd["transitions"]
#     etat_courant = afd["initial"]
#     etats_finaux = afd["finaux"]
#
#     # On retire epsilon de l'alphabet utilisé pour lire le mot.
#     alphabet = set(alphabet) - {"ε", ""}
#
#     # Découpage du mot en symboles.
#     symboles = segmenter_mot(mot, alphabet)
#
#     if symboles is None:
#         return {
#             "statut": "AMBIGU",
#             "accepte": False,
#             "message": (
#                 "Le mot possède plusieurs découpages possibles. "
#                 "Fournissez une liste explicite de symboles."
#             ),
#             "parcours": []
#         }
#
#     if not symboles and mot != "" and mot != [] and mot != ():
#         return {
#             "statut": "ERREUR_ALPHABET",
#             "accepte": False,
#             "message": f"Le mot {mot!r} ne peut pas être formé avec l'alphabet.",
#             "parcours": []
#         }
#
#     parcours = []
#
#     # Lecture des symboles.
#     for position, symbole in enumerate(symboles):
#
#         cle = (etat_courant, symbole)
#
#         if cle not in transitions:
#             return {
#                 "statut": "REJETE",
#                 "accepte": False,
#                 "message": f"Aucune transition pour le symbole {symbole!r}.",
#                 "etat_final": etat_courant,
#                 "parcours": parcours
#             }
#
#         nouvel_etat = transitions[cle]
#
#         parcours.append({
#             "position": position,
#             "symbole": symbole,
#             "depart": etat_courant,
#             "arrivee": nouvel_etat
#         })
#
#         etat_courant = nouvel_etat
#
#     accepte = etat_courant in etats_finaux
#
#     return {
#         "statut": "ACCEPTE" if accepte else "REJETE",
#         "accepte": accepte,
#         "message": "Mot accepté." if accepte else "Mot rejeté.",
#         "etat_final": etat_courant,
#         "parcours": parcours
#     }
# def segmenter_mot(mot, alphabet):
#     """
#     Découpe un mot en symboles de l'alphabet.
#
#     Retour :
#       - une liste si un seul découpage existe ;
#       - None si plusieurs découpages existent ;
#       - [] si aucun découpage n'existe.
#     """
#
#     if isinstance(mot, (list, tuple)):
#         symboles = list(mot)
#         return symboles if all(s in alphabet for s in symboles) else []
#
#     if not isinstance(mot, str):
#         raise TypeError("Le mot doit être une chaîne ou une liste de symboles.")
#
#     dp = [[] for _ in range(len(mot) + 1)]
#     dp[0] = [()]
#
#     symboles_alphabet = sorted(alphabet, key=len, reverse=True)
#
#     for position in range(len(mot)):
#         if not dp[position]:
#             continue
#
#         for symbole in symboles_alphabet:
#             if not mot.startswith(symbole, position):
#                 continue
#
#             fin = position + len(symbole)
#
#             for chemin in dp[position]:
#                 candidat = chemin + (symbole,)
#
#                 if candidat not in dp[fin]:
#                     dp[fin].append(candidat)
#
#                 if len(dp[fin]) >= 2:
#                     break
#
#             if len(dp[fin]) >= 2:
#                 break
#
#     solutions = dp[len(mot)]
#
#     if not solutions:
#         return []
#
#     if len(solutions) > 1:
#         return None
#
#     return list(solutions[0])


# def reconnaitre_mot(afd, mot):
#     """Teste un mot sur un AFD et retourne son parcours."""
#
#     alphabet = set(afd["alphabet"]) - {"ε", ""}
#     transitions = afd["transitions"]
#     etat_courant = afd["initial"]
#     etats_finaux = afd["finaux"]
#
#     symboles = segmenter_mot(mot, alphabet)
#
#     if symboles is None:
#         return {
#             "statut": "AMBIGU",
#             "accepte": False,
#             "message": (
#                 "Plusieurs découpages sont possibles. "
#                 "Fournissez une liste explicite de symboles."
#             ),
#             "parcours": []
#         }
#
#     if not symboles and mot != "" and mot != [] and mot != ():
#         return {
#             "statut": "ERREUR_ALPHABET",
#             "accepte": False,
#             "message": f"Le mot {mot!r} ne peut pas être formé avec l'alphabet.",
#             "parcours": []
#         }
#
#     parcours = []
#
#     for position, symbole in enumerate(symboles):
#         cle = (etat_courant, symbole)
#
#         if cle not in transitions:
#             return {
#                 "statut": "REJETE",
#                 "accepte": False,
#                 "message": f"Aucune transition pour {symbole!r}.",
#                 "etat_final": etat_courant,
#                 "parcours": parcours
#             }
#
#         nouvel_etat = transitions[cle]
#
#         parcours.append({
#             "position": position,
#             "symbole": symbole,
#             "depart": etat_courant,
#             "arrivee": nouvel_etat
#         })
#
#         etat_courant = nouvel_etat
#
#     accepte = etat_courant in etats_finaux
#
#     return {
#         "statut": "ACCEPTE" if accepte else "REJETE",
#         "accepte": accepte,
#         "message": "Mot accepté." if accepte else "Mot rejeté.",
#         "etat_final": etat_courant,
#         "parcours": parcours
#     }
# def afficher_etat(etat):
#     """
#     Transforme un état ou un ensemble d'états
#     en représentation lisible pour l'interface.
#     """
#
#     if etat is None:
#         return "∅"
#
#     # Collections d'états
#     if isinstance(etat, (set, frozenset)):
#         elements = sorted(
#             (afficher_etat(e) for e in etat)
#         )
#         return "{" + ", ".join(elements) + "}"
#
#     if isinstance(etat, (list, tuple)):
#         elements = [afficher_etat(e) for e in etat]
#         return "{" + ", ".join(elements) + "}"
#
#     # État simple
#     if isinstance(etat, (str, int, float)):
#         return str(etat)
#
#     # Recherche d'un identifiant lisible sur un objet
#     for attribut in (
#         "name",
#         "nom",
#         "label",
#         "id",
#         "state_id",
#         "identifier",
#         "numero",
#         "number",
#         "index",
#     ):
#         valeur = getattr(etat, attribut, None)
#
#         if valeur is not None and not callable(valeur):
#             return str(valeur)
#
#     # Dernier recours : éviter l'affichage de l'adresse mémoire.
#     return type(etat).__name__
#
#
# def segmenter_mot(mot, alphabet):
#     """
#     Découpe un mot en symboles de l'alphabet.
#
#     Retour :
#         - une liste si un seul découpage existe ;
#         - None si plusieurs découpages existent ;
#         - [] si aucun découpage n'existe.
#     """
#
#     alphabet = set(alphabet)
#
#     if isinstance(mot, (list, tuple)):
#         symboles = list(mot)
#
#         if all(s in alphabet for s in symboles):
#             return symboles
#
#         return []
#
#     if not isinstance(mot, str):
#         raise TypeError(
#             "Le mot doit être une chaîne ou une liste de symboles."
#         )
#
#     dp = [[] for _ in range(len(mot) + 1)]
#     dp[0] = [()]
#
#     symboles_alphabet = sorted(
#         alphabet,
#         key=len,
#         reverse=True
#     )
#
#     for position in range(len(mot)):
#
#         if not dp[position]:
#             continue
#
#         for symbole in symboles_alphabet:
#
#             if not symbole:
#                 continue
#
#             if not mot.startswith(symbole, position):
#                 continue
#
#             fin = position + len(symbole)
#
#             for chemin in dp[position]:
#
#                 candidat = chemin + (symbole,)
#
#                 if candidat not in dp[fin]:
#                     dp[fin].append(candidat)
#
#                 if len(dp[fin]) >= 2:
#                     break
#
#             if len(dp[fin]) >= 2:
#                 break
#
#     solutions = dp[len(mot)]
#
#     if not solutions:
#         return []
#
#     if len(solutions) > 1:
#         return None
#
#     return list(solutions[0])
#
#
# def reconnaitre_mot(afd, mot):
#     """
#     Reconnaît un mot sur un AFD et retourne
#     son résultat ainsi que le parcours détaillé.
#     """
#
#     alphabet = set(afd["alphabet"]) - {"ε", ""}
#     transitions = afd["transitions"]
#     etat_courant = afd["initial"]
#     etats_finaux = afd["finaux"]
#
#     symboles = segmenter_mot(mot, alphabet)
#
#     # Découpage ambigu
#     if symboles is None:
#         return {
#             "statut": "AMBIGU",
#             "accepte": False,
#             "message": (
#                 "Plusieurs découpages sont possibles. "
#                 "Fournissez une liste explicite de symboles."
#             ),
#             "parcours": []
#         }
#
#     # Mot non formable avec l'alphabet
#     if (
#         not symboles
#         and mot != ""
#         and mot != []
#         and mot != ()
#     ):
#         return {
#             "statut": "ERREUR_ALPHABET",
#             "accepte": False,
#             "message": (
#                 f"Le mot {mot!r} ne peut pas être formé "
#                 "avec l'alphabet."
#             ),
#             "parcours": []
#         }
#
#     parcours = []
#
#     # Lecture du mot
#     for position, symbole in enumerate(symboles):
#
#         cle = (etat_courant, symbole)
#
#         if cle not in transitions:
#
#             return {
#                 "statut": "REJETE",
#                 "accepte": False,
#                 "message": (
#                     f"Aucune transition pour "
#                     f"le symbole {symbole!r}."
#                 ),
#                 "etat_final": afficher_etat(etat_courant),
#                 "parcours": parcours
#             }
#
#         nouvel_etat = transitions[cle]
#
#         # Enregistrement des états sous forme lisible
#         parcours.append({
#             "position": position,
#             "symbole": symbole,
#             "depart": afficher_etat(etat_courant),
#             "arrivee": afficher_etat(nouvel_etat)
#         })
#
#         etat_courant = nouvel_etat
#
#     accepte = etat_courant in etats_finaux
#
#     return {
#         "statut": "ACCEPTE" if accepte else "REJETE",
#         "accepte": accepte,
#         "message": (
#             "Mot accepté."
#             if accepte
#             else "Mot rejeté."
#         ),
#         "etat_final": afficher_etat(etat_courant),
#         "parcours": parcours
#     }
