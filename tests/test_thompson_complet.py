from coeur.AFN import compiler_regex
from coeur.adaptateur_afn import convertir_afn_en_dictionnaire
from coeur.afn_afd import afn_vers_afd
from coeur.reconnaissance import reconnaitre_mot


def construire_afd(regex, alphabet):
    afn = compiler_regex(regex, alphabet)
    afn_converti = convertir_afn_en_dictionnaire(afn, alphabet)
    return afn_vers_afd(afn_converti)


def test_thompson_union_et_etoile():
    afd = construire_afd("(a|b)*c", {"a", "b", "c"})

    assert reconnaitre_mot(afd, "c")["accepte"]
    assert reconnaitre_mot(afd, "abc")["accepte"]
    assert reconnaitre_mot(afd, "bbac")["accepte"]
    assert not reconnaitre_mot(afd, "ab")["accepte"]


def test_thompson_plus():
    afd = construire_afd("a+", {"a"})

    assert reconnaitre_mot(afd, "a")["accepte"]
    assert reconnaitre_mot(afd, "aaaa")["accepte"]
    assert not reconnaitre_mot(afd, "")["accepte"]


def test_thompson_optionnel():
    afd = construire_afd("a?", {"a"})

    assert reconnaitre_mot(afd, "")["accepte"]
    assert reconnaitre_mot(afd, "a")["accepte"]
    assert not reconnaitre_mot(afd, "aa")["accepte"]


def test_thompson_epsilon():
    afd = construire_afd("ε", {"a", "b"})

    assert reconnaitre_mot(afd, "")["accepte"]
    assert not reconnaitre_mot(afd, "a")["accepte"]


def test_thompson_classe_caracteres():
    afd = construire_afd("[a-b]b", {"a", "b"})

    assert reconnaitre_mot(afd, "ab")["accepte"]
    assert reconnaitre_mot(afd, "bb")["accepte"]
    assert not reconnaitre_mot(afd, "cb")["accepte"]


def test_thompson_symbole_compose():
    alphabet = {"bonjour", "a"}
    afd = construire_afd("{bonjour}a", alphabet)

    assert reconnaitre_mot(afd, ["bonjour", "a"])["accepte"]