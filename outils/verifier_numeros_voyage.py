#!/usr/bin/env python3
"""Revérifie les numéros d'urgence du mode Voyage sur les fiches Conseils aux voyageurs (29/11/2026).

    python3 outils/verifier_numeros_voyage.py

Pour chaque pays hors UE, télécharge les rubriques « contacts utiles », « sécurité », « informations utiles »
et « santé » de diplomatie.gouv.fr, et dit pour chaque numéro s'il y figure, avec le contexte.
À relancer avant chaque version publique. Bibliothèque standard uniquement.
"""
import html
import importlib.util
import re
import time
import urllib.request
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("cv", RACINE / "outils" / "construire_voyage.py")
cv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cv)

SLUG = {"ZA": "afrique-du-sud", "DZ": "algerie", "AD": "andorre", "AR": "argentine", "AU": "australie", "BR": "bresil", "KH": "cambodge",
        "CA": "canada", "CV": "cap-vert", "CL": "chili", "CN": "chine", "KR": "coree-du-sud", "CI": "cote-d-ivoire", "CU": "cuba", "EG": "egypte",
        "AE": "emirats-arabes-unis", "ES": "espagne", "US": "etats-unis", "GR": "grece", "IN": "inde", "ID": "indonesie", "IS": "islande",
        "IL": "israel-palestine", "JP": "japon", "MG": "madagascar", "MA": "maroc", "MU": "maurice", "MX": "mexique", "MC": "monaco",
        "NO": "norvege", "NZ": "nouvelle-zelande", "PE": "perou", "PH": "philippines", "DO": "republique-dominicaine", "GB": "royaume-uni",
        "SN": "senegal", "LK": "sri-lanka", "CH": "suisse", "TH": "thailande", "TN": "tunisie", "TR": "turquie", "VN": "vietnam"}


def texte(slug: str) -> str:
    out = ""
    for rubrique in ("contacts-utiles", "securite", "informations-utiles", "sante"):
        url = f"https://www.diplomatie.gouv.fr/fr/information-par-pays/{slug}/conseils-aux-voyageurs-{rubrique}"
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60) as r:
                t = r.read().decode("utf-8", "replace")
        except Exception as e:
            print(f"  (rubrique {rubrique} inaccessible : {e})")
            continue
        t = re.sub(r"<script.*?</script>|<style.*?</style>", "", t, flags=re.S)
        out += " " + re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))
        time.sleep(1)
    return out


def main() -> None:
    pays = {c: (n, nums) for c, n, z, l, nums in cv.HORS_UE}
    pays.update({c: (cv.UE[c], v) for c, v in cv.COMPLEMENTS_UE.items()})
    ecarts = 0
    for code, (nom, nums) in pays.items():
        x = texte(SLUG[code])
        print(f"== {nom}")
        for service, numero, verifie in nums:
            m = re.search(r"(?<![\d+])" + re.escape(numero) + r"(?!\d)", x)
            etat = "présent" if m else "absent"
            if bool(m) != verifie:
                ecarts += 1
                etat += "  <-- à revoir (marqué " + ("vérifié" if verifie else "à confirmer") + ")"
            contexte = x[max(0, m.start() - 60):m.end() + 20] if m else ""
            print(f"  {numero:>16}  {service:<40} {etat}  {contexte}")
    print(f"\n{ecarts} écart(s) entre les fiches et le contenu de l'application.")


if __name__ == "__main__":
    main()
