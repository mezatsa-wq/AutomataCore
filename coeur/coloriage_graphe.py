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
# # from graphviz import Digraph
# #
# #
# # def afficher_afd(
# #     afd,
# #     etat_actif=None,
# #     etats_visites=None,
# #     transition_active=None
# # ):
# #     etats_visites = etats_visites or set()
# #
# #     transitions = afd["transitions"]
# #     initial = afd["initial"]
# #     finaux = afd["finaux"]
# #
# #     etats = {initial}
# #
# #     for (depart, symbole), arrivee in transitions.items():
# #         etats.add(depart)
# #         etats.add(arrivee)
# #
# #     graphe = Digraph(format="png")
# #
# #     graphe.attr(rankdir="LR")
# #
# #     noms = {etat: f"Q{i}" for i, etat in enumerate(etats)}
# #
# #     graphe.node(
# #         "depart",
# #         label="",
# #         shape="point"
# #     )
# #
# #     graphe.edge("depart", noms[initial])
# #
# #     for etat in etats:
# #
# #         couleur = "#FFFFFF"
# #
# #         if etat in etats_visites:
# #             couleur = "#BBF7D0"
# #
# #         if etat == etat_actif:
# #             couleur = "#BFDBFE"
# #
# #         if etat in finaux:
# #             couleur = "#DDD6FE"
# #
# #         graphe.node(
# #             noms[etat],
# #             shape="doublecircle" if etat in finaux else "circle",
# #             style="filled",
# #             fillcolor=couleur
# #         )
# #
# #     for (depart, symbole), arrivee in transitions.items():
# #
# #         couleur = "#64748B"
# #
# #         if transition_active == (depart, symbole, arrivee):
# #             couleur = "#16A34A"
# #
# #         graphe.edge(
# #             noms[depart],
# #             noms[arrivee],
# #             label=str(symbole),
# #             color=couleur
# #         )
# #
# #     return graphe