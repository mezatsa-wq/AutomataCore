from pathlib import Path

from coeur.AFN import compiler_regex
from coeur.adaptateur_afn import convertir_afn_en_dictionnaire
from coeur.afn_afd import afn_vers_afd

from visualization.graph_generator import generer_image_afn
from coeur.dessiner_afd import dessiner_afd


def test_dessin_afn_et_afd():

    alphabet = {"a", "b", "c"}
    regex = "(a|b)*c"

    # Construction de l'AFN
    afn = compiler_regex(regex, alphabet)

    chemin_afn = generer_image_afn(
        afn,
        "outputs/test_afn",
        regex
    )

    assert Path(chemin_afn).exists()

    # Conversion et déterminisation
    afn_dict = convertir_afn_en_dictionnaire(afn, alphabet)
    afd = afn_vers_afd(afn_dict)

    # Dessin de l'AFD
    chemin_afd = dessiner_afd(
        afd,
        "outputs/test_afd"
    )

    assert Path(chemin_afd).exists()

    print("Visualisation AFN et AFD réussie !")