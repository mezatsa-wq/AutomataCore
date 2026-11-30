# from graphviz import Digraph
# from coeur.afn_afd import afn_vers_afd
# from  coeur.syntax import EPSILON
#
# def nom_etat(etat):
#     return "{"+",".join(sorted(map(str,etat)))+"}"
#
# def dessiner_afd(afd,nom_fichier="afd"):
#     dot= Digraph("AFD",format="png")
#     dot.attr(rankdir="LR")
#     etats={afd["initial"]} | set(afd["finaux"])
#
#     for(source,lettre), cible in afd["transitions"].items():
#         etats.add(source)
#         etats.add(cible)
#
#     for etat in etats:
#         if etat in afd["finaux"]:
#             dot.node(nom_etat(etat), shape="doublecircle")
#         else:
#             dot.node(nom_etat(etat), shape="circle")
#     dot.node("debut",label="", shape="none",width="0", height="0")
#     dot.edge("debut",nom_etat(afd["initial"]))
#
#     for (source,lettre), cible in afd["transitions"].items():
#         dot.edge(nom_etat(source), nom_etat(cible), label=lettre)
#     dot.render(nom_fichier,cleanup=True, view=True)
#
#
# if __name__=="__main__":
#         afn={
#             "alphabet":{"a" , "b"},
#             "initial": 0,
#             "finaux":{3},
#             "transitions":{
#                 (0, EPSILON):{1},
#                 (0, "a"):{0,1},
#                 (0, "b"):{0},
#                 (1, "b"):{2},
#                 (2, "b"):{3},
#            },
#         }
#         afd=afn_vers_afd(afn)
#         dessiner_afd(afd, "afd_exemple")
from pathlib import Path
from graphviz import Digraph

from coeur.syntax import EPSILON


def nom_etat(etat):
    """Transforme un ensemble d'états en nom lisible."""

    return "{" + ",".join(sorted(map(str, etat))) + "}"


def dessiner_afd(afd, nom_fichier="afd", view=False):
    """
    Génère l'image PNG d'un AFD.

    Paramètres :
        afd : dictionnaire représentant l'AFD.
        nom_fichier : nom ou chemin du fichier de sortie.
        view : ouvre éventuellement l'image avec le visualiseur externe.

    Retour :
        Chemin absolu de l'image PNG générée.
    """

    if not isinstance(afd, dict):
        raise TypeError("L'AFD doit être un dictionnaire.")

    for cle in ("initial", "finaux", "transitions", "alphabet"):
        if cle not in afd:
            raise ValueError(f"Information manquante dans l'AFD : {cle}")

    graphe = Digraph(
        name="AFD",
        comment="Automate Fini Déterministe",
        format="png",
        engine="dot"
    )

    graphe.attr(
        rankdir="LR",
        nodesep="0.45",
        ranksep="0.65",
        dpi="150",
        bgcolor="white"
    )

    graphe.attr(
        "node",
        fontname="Arial",
        fontsize="11",
        style="filled",
        fillcolor="#EAF0FF",
        color="#334155",
        penwidth="1.5"
    )

    graphe.attr(
        "edge",
        fontname="Arial",
        fontsize="10",
        color="#475569",
        fontcolor="#1E293B",
        penwidth="1.3",
        arrowsize="0.8"
    )

    # Récupération de tous les états présents dans l'AFD.
    etats = {afd["initial"]} | set(afd["finaux"])

    for (source, symbole), cible in afd["transitions"].items():
        etats.add(source)
        etats.add(cible)

    # Attribution d'identifiants Graphviz uniques.
    identifiants = {
        etat: f"q{indice}"
        for indice, etat in enumerate(etats)
    }

    # Création de la flèche de départ.
    graphe.node(
        "debut",
        label="",
        shape="point",
        width="0.08"
    )

    graphe.edge("debut", identifiants[afd["initial"]])

    # Création des états.
    for etat in etats:
        nom = identifiants[etat]
        etiquette = nom_etat(etat)

        if etat == afd["initial"] and etat in afd["finaux"]:
            forme = "doublecircle"
            couleur = "#DCFCE7"
        elif etat in afd["finaux"]:
            forme = "doublecircle"
            couleur = "#DCFCE7"
        else:
            forme = "circle"
            couleur = "#EAF0FF"

        graphe.node(
            nom,
            label=etiquette,
            shape=forme,
            fillcolor=couleur
        )

    # Création des transitions.
    for (source, symbole), cible in afd["transitions"].items():

        etiquette = "ε" if symbole in ("", EPSILON) else str(symbole)

        graphe.edge(
            identifiants[source],
            identifiants[cible],
            label=etiquette
        )

    # Génération sans ouverture d'une fenêtre externe par défaut.
    chemin_sortie = graphe.render(
        filename=str(nom_fichier),
        view=view,
        cleanup=True
    )

    return str(Path(chemin_sortie).resolve())


if __name__ == "__main__":
    from coeur.afn_afd import afn_vers_afd

    afn = {
        "alphabet": {"a", "b", EPSILON},
        "initial": 0,
        "finaux": {3},
        "transitions": {
            (0, EPSILON): {1},
            (0, "a"): {0, 1},
            (0, "b"): {0},
            (1, "b"): {2},
            (2, "b"): {3},
        },
    }

    afd = afn_vers_afd(afn)
    chemin = dessiner_afd(afd, "afd_exemple")

    print("Image de l'AFD générée :", chemin)