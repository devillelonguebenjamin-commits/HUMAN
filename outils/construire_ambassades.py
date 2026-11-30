#!/usr/bin/env python3
"""Ambassades et consulats de France pour le mode Voyage (29/11/2026).

Source : « Coordonnées des représentations diplomatiques », ministère de l'Europe et des Affaires étrangères,
data.gouv.fr, Licence Ouverte (fichier du 08/12/2020 : adresses, téléphones, positions GPS).
Le fichier ayant cinq ans, la liste vient de la fiche actuelle de chaque pays (diplomatie.gouv.fr, rubrique
« contacts utiles », cartes « Liste des représentations françaises ») : nom, adresse, téléphone, site.
Le fichier de 2020 ne sert qu'à la position GPS (et à la permanence d'urgence) ; si l'adresse a changé,
la position est marquée « approchée » et l'itinéraire se fait par l'adresse. Un poste absent de la fiche
actuelle (fermé) n'est pas repris. Pages gardées en cache dans essais/fiches (le site bloque les visites rapprochées).

    python3 outils/construire_ambassades.py

Écrit contenus/voyage/ambassades_v1.json et sa copie dans les ressources du cœur. Bibliothèque standard uniquement.
"""
from __future__ import annotations

import html
import json
import re
import time
import unicodedata
import urllib.error
import urllib.request
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
SOURCE = "https://static.data.gouv.fr/resources/coordonnees-des-representations-diplomatiques/20201208-151114/flux-cav-app-representations.json"
FICHE = "https://www.diplomatie.gouv.fr/fr/information-par-pays/{}/conseils-aux-voyageurs-contacts-utiles"
SLUGS_SPECIAUX = {"ca": "canada", "ilps": "israel-palestine", "mk": "macedoine-du-nord"}
AGENT = {"User-Agent": "Mozilla/5.0 (SIJAMAIS, mise a jour annuelle)"}
# Fiches inaccessibles aux robots et postes fermés ou suspendus : on ne reprend pas les données de 2020 [MEMOIRE, à vérifier] :
# Afghanistan (ambassade fermée en août 2021), Niger (fermée en janvier 2024), Soudan (activités suspendues en avril 2023).
EXCLUS = {"af", "ne", "sd"}


def lire(url: str) -> str:
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=60) as r:
                return r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code in (403, 404):  # refus ou page absente : inutile d'insister
                return e.read().decode("utf-8", "replace")
            time.sleep(5 * (i + 1))
        except Exception:
            time.sleep(5 * (i + 1))
    return ""


def texte(h: str) -> str:
    h = re.sub(r"<script.*?</script>|<style.*?</style>", "", h or "", flags=re.S)
    h = re.sub(r"<(br|/p|/li|/h\d|/div|/td|/tr)[^>]*>", "\n", h)
    return html.unescape(re.sub(r"<[^>]+>", " ", h))


def propre(h: str) -> str:
    return re.sub(r"\s+", " ", texte(h)).strip()


def chiffres(t: str) -> str:
    return re.sub(r"\D", "", t)


def sans_accents(t: str) -> str:
    return unicodedata.normalize("NFD", t).encode("ascii", "ignore").decode().lower()


def slug(nom: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", sans_accents(nom)).strip("-")


def telephones(t: str) -> list[str]:
    return [m.strip() for m in re.findall(r"\+\s?\d[\d\s().-]{6,}\d", t)]


CACHE = RACINE / "essais" / "fiches"


def fiche(slug_pays: str) -> str | None:
    """Fiche « contacts utiles » actuelle, gardée en cache (essais/, ignoré par git). None si le site refuse l'accès."""
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / f"{slug_pays}.html"
    if f.exists() and "Accès refusé" not in f.read_text(encoding="utf-8", errors="replace")[:3000]:
        return f.read_text(encoding="utf-8", errors="replace")
    # Certaines fiches répondent toujours « Accès refusé » (403) même quand les autres passent : un seul nouvel essai.
    for attente in (0, 20):
        time.sleep(attente)
        h = lire(FICHE.format(slug_pays))
        time.sleep(3)  # le site bloque les visites trop rapprochées
        if h and "Accès refusé" not in h[:3000]:
            f.write_text(h, encoding="utf-8")
            return h
    return None


def cartes(h: str) -> list[dict]:
    """Les cartes « Liste des représentations françaises » de la fiche : nom, adresse, téléphone, site."""
    out = []
    for a in re.findall(r'<article class="node node--view-mode-carte-representations-francaises">(.*?)</article>', h, flags=re.S):
        def champ(classe: str) -> str:
            m = re.search(r'class="' + classe + r'"[^>]*>(.*?)</span>', a, flags=re.S)
            return propre(m.group(1)) if m else ""
        titre = re.search(r'field--name-title[^>]*>(.*?)</span>', a, flags=re.S)
        tel = re.search(r'href="tel:([^"]*)"', a)
        site = re.search(r'class="fr-btn fr-btn--tertiary" href="([^"]+)"', a)
        out.append({"nom": propre(titre.group(1)) if titre else "", "rue": champ("address-line1"), "cp": champ("postal-code"),
                    "ville": champ("locality"), "telephone": html.unescape(tel.group(1)).strip() if tel else "",
                    "site": site.group(1) if site else ""})
    return out


def utile(nom: str) -> bool:
    return bool(re.match(r"(Ambassade de France|Consulat général de France|Consulat de France|Section consulaire)", nom))


def genre(nom: str) -> str:
    if nom.startswith("Ambassade"):
        return "ambassade"
    if nom.startswith("Consulat général"):
        return "consulat général"
    if nom.startswith("Section consulaire"):
        return "section consulaire"
    return "consulat"


def mots(t: str) -> set[str]:
    return {m for m in re.findall(r"[a-z0-9]{4,}", sans_accents(t))}


def main() -> None:
    brut = json.loads(lire(SOURCE))
    sortie: dict[str, list[dict]] = {}
    bilan = {"representations": 0, "recoupees": 0, "non_recoupees": 0, "tel_fiche": 0, "tel_ancien": 0, "position_approchee": 0,
             "pays_sans_poste": [], "pays_inaccessibles": []}
    for iso, liste in sorted(brut.items()):
        liste = [x for x in (liste if isinstance(liste, list) else [liste]) if x.get("latitude")]
        pays = next((x.get("pays") for x in liste if x.get("pays")), "")
        code = {"ilps": "IL"}.get(iso, iso.upper())
        if len(code) != 2 or not pays:
            continue
        h = fiche(SLUGS_SPECIAUX.get(iso, slug(pays)))
        anciens = [x for x in liste if "FERM" not in x.get("nom", "").upper()]
        if h is None and iso in EXCLUS:
            bilan["pays_sans_poste"].append(pays + " (poste fermé ou suspendu)")
            continue
        if h is None:
            # Fiche inaccessible : on garde le fichier de 2020, signalé comme non recoupé.
            bilan["pays_inaccessibles"].append(pays)
            for x in anciens:
                sortie.setdefault(code, []).append(entree(x, None))
                bilan["non_recoupees"] += 1
            continue
        actuelles = [c for c in cartes(h) if utile(c["nom"]) and "FERM" not in sans_accents(c["nom"]).upper()]
        if not actuelles:
            bilan["pays_sans_poste"].append(pays)
            continue
        for c in actuelles:
            ancien = (next((x for x in anciens if sans_accents(x.get("nom", "")).split() == sans_accents(c["nom"]).split()), None)
                      or next((x for x in anciens if c["ville"] and sans_accents(c["ville"]) in sans_accents(x.get("ville", "") + " " + x.get("nom", ""))
                               and genre(c["nom"]).split()[0] == (x.get("type") or "").split("_")[0]), None)
                      or next((x for x in anciens if c["ville"] and sans_accents(c["ville"]) in sans_accents(x.get("ville", "") + " " + x.get("nom", ""))), None))
            approx = False
            if ancien is None and genre(c["nom"]) == "ambassade":
                # L'ambassade a changé de ville (ex. Maurice : Port-Louis puis Moka) : position de l'ancienne, approchée.
                ancien, approx = next((x for x in anciens if x.get("type") == "ambassade"), None), True
            sortie.setdefault(code, []).append(entree(ancien, c))
            if approx:
                sortie[code][-1]["positionApprochee"] = True
            bilan["recoupees"] += 1
            bilan["tel_fiche" if c["telephone"] else "tel_ancien"] += 1
            if sortie[code][-1]["positionApprochee"]:
                bilan["position_approchee"] += 1
    bilan["representations"] = sum(len(v) for v in sortie.values())
    contenu = {"version": "1.1", "date": "2026-11-29",
               "source": "Ministère de l'Europe et des Affaires étrangères : fiches Conseils aux voyageurs (diplomatie.gouv.fr, 29/11/2026) ; positions GPS du fichier « Coordonnées des représentations diplomatiques » (data.gouv.fr, Licence Ouverte, 08/12/2020)",
               "pays": sortie}
    t = json.dumps(contenu, ensure_ascii=False, separators=(",", ":"))
    for cible in (RACINE / "contenus" / "voyage" / "ambassades_v1.json", RACINE / "app" / "SijamaisKit" / "Sources" / "SijamaisCore" / "Ressources" / "ambassades.json"):
        cible.write_text(t + "\n", encoding="utf-8")
    print(json.dumps({k: (v if not isinstance(v, list) else v) for k, v in bilan.items()}, ensure_ascii=False))


def entree(ancien: dict | None, actuelle: dict | None) -> dict:
    """Fusion : la fiche actuelle fait foi (nom, adresse, téléphone, site) ; le fichier de 2020 donne la position GPS."""
    a = ancien or {}
    if actuelle:
        nom, ville = actuelle["nom"], actuelle["ville"] or a.get("ville", "")
        adresse = " ".join(x for x in (actuelle["rue"], actuelle["cp"]) if x)
        tel_fiche = re.sub(r"^\s*T[ée]l\s*:?\s*", "", actuelle["telephone"]).strip()
        if len(chiffres(tel_fiche)) < 9:  # numéro tronqué sur la fiche : on garde l'ancien, à confirmer
            tel_fiche = ""
        tel_ancien = propre(a.get("téléphone", "")).split(" ou ")[0]
        if tel_fiche and len(chiffres(tel_ancien)) > len(chiffres(tel_fiche)) and chiffres(tel_ancien).startswith(chiffres(tel_fiche)):
            tel_fiche = ""  # numéro tronqué sur la fiche (ex. Washington) : l'ancien, complet, à confirmer
        tel = tel_fiche or tel_ancien
        verifie = bool(tel_fiche)
        site = actuelle["site"] or propre(a.get("url", ""))
        # Position douteuse si l'adresse a changé depuis 2020 (aucun mot commun), ou sans correspondance.
        approchee = not ancien or not (mots(actuelle["rue"]) & mots(a.get("adresse", "")))
    else:
        nom, ville = re.sub(r"\s+", " ", a.get("nom", "")).strip(), a.get("ville", "")
        adresse, tel, verifie, site, approchee = propre(a.get("adresse", "")), propre(a.get("téléphone", "")).split(" ou ")[0], False, propre(a.get("url", "")), False
    urgence = telephones(propre(a.get("urgences", "")))
    return {"nom": nom, "type": genre(nom), "adresse": adresse, "ville": ville, "telephone": tel, "telephoneVerifie": verifie,
            "urgence": urgence[0] if urgence else "", "courriel": propre(a.get("courriel", "")), "site": site,
            "latitude": round(float(a["latitude"]), 6) if a.get("latitude") else None,
            "longitude": round(float(a["longitude"]), 6) if a.get("longitude") else None,
            "positionApprochee": bool(approchee), "recoupee": actuelle is not None}


if __name__ == "__main__":
    main()
