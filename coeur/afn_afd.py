from coeur.syntax import EPSILON
def epsilon_fermeture(etats,transitions):
    resultat=set(etats)
    a_traiter=list(etats)
    while a_traiter:
        etat=a_traiter.pop()
        for voisin in transitions.get((etat,EPSILON),set()):
            if voisin not in resultat:
                resultat.add(voisin)
                a_traiter.append(voisin)
    return frozenset(resultat)

def afn_vers_afd(afn):
    trans_afn=afn["transitions"]
    initial=epsilon_fermeture({afn["initial"]},trans_afn)
    transitions={}
    finaux=set()
    vus={initial}
    a_traiter=[initial]
    while a_traiter:
        courant=a_traiter.pop()
        if courant & afn["finaux"]:
            finaux.add(courant)
        for lettre in afn["alphabet"]:
            if lettre==EPSILON:
                continue
            suivant=set()
            for etat in courant:
                suivant=suivant.union(trans_afn.get((etat,lettre),set()))
            if not suivant:
                continue
            suivant=epsilon_fermeture(suivant,trans_afn)
            transitions[(courant, lettre)]=suivant
            if suivant not in vus:
                vus.add(suivant)
                a_traiter.append(suivant)
    return{"alphabet":afn["alphabet"] -{EPSILON},"initial":initial,"finaux":finaux,"transitions":transitions}
# from coeur.syntax import EPSILON
#
#
# def epsilon_fermeture(etats, transitions):
#     """Calcule la fermeture epsilon d'un ensemble d'états."""
#
#     resultat = set(etats)
#     a_traiter = list(etats)
#
#     while a_traiter:
#         etat = a_traiter.pop()
#
#         destinations = transitions.get(
#             (etat, EPSILON), set()
#         )
#
#         for voisin in destinations:
#             if voisin not in resultat:
#                 resultat.add(voisin)
#                 a_traiter.append(voisin)
#
#     return frozenset(resultat)
#
#
# def afn_vers_afd(afn):
#     """
#     Déterminisation d'un AFN par la méthode des sous-ensembles.
#
#     Chaque état de l'AFD représente un ensemble d'états de l'AFN.
#     """
#
#     if not isinstance(afn, dict):
#         raise TypeError("L'AFN doit être fourni sous forme de dictionnaire.")
#
#     for cle in ("alphabet", "transitions", "initial", "finaux"):
#         if cle not in afn:
#             raise ValueError(f"Information manquante dans l'AFN : {cle}")
#
#     trans_afn = afn["transitions"]
#     etats_finaux_afn = set(afn["finaux"])
#
#     alphabet = set(afn["alphabet"]) - {EPSILON, ""}
#
#     if not alphabet:
#         raise ValueError("L'alphabet de l'automate est vide.")
#
#     # État initial de l'AFD
#     initial = epsilon_fermeture(
#         {afn["initial"]},
#         trans_afn
#     )
#
#     transitions_afd = {}
#     etats_finaux_afd = set()
#
#     vus = {initial}
#     a_traiter = [initial]
#
#     while a_traiter:
#
#         courant = a_traiter.pop(0)
#
#         # Un état AFD est final s'il contient
#         # au moins un état final de l'AFN.
#         if not courant.isdisjoint(etats_finaux_afn):
#             etats_finaux_afd.add(courant)
#
#         for symbole in sorted(alphabet):
#
#             suivant = set()
#
#             # Déplacement sur le symbole
#             for etat in courant:
#                 destinations = trans_afn.get(
#                     (etat, symbole),
#                     set()
#                 )
#                 suivant.update(destinations)
#
#             # Fermeture epsilon
#             suivant = epsilon_fermeture(
#                 suivant,
#                 trans_afn
#             )
#
#             # Enregistrement de la transition,
#             # y compris vers l'état puits ∅.
#             transitions_afd[(courant, symbole)] = suivant
#
#             if suivant not in vus:
#                 vus.add(suivant)
#                 a_traiter.append(suivant)
#
#     return {
#         "alphabet": alphabet,
#         "initial": initial,
#         "finaux": etats_finaux_afd,
#         "transitions": transitions_afd,
#     }