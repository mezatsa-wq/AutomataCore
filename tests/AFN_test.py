import coeur
from coeur.AFN import compiler_regex
from visualization.graph_generator import generer_image_afn


def tester_construction_afn():
    alphabet = {"a", "b", "c"}
    regex = "(a|b)*c"

    # 1. Construction de l'AFN
    afn = compiler_regex(regex, alphabet)
    generer_image_afn(afn,"pagemonAutomte")

    # 2. Vérifications de base de l'AFN
    assert afn is not None, "Erreur : L'AFN ne doit pas être vide."
    assert afn.start is not None, "Erreur : L'AFN doit posséder un état initial."
    assert afn.accept is not None, "Erreur : L'AFN doit posséder un état final."
    assert len(afn.start.transitions) > 0, "Erreur : L'état initial doit avoir au moins une transition."

    print("✅ Test de construction de l'AFN réussi !")


if __name__ == "__main__":
    tester_construction_afn()