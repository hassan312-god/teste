# Politique des Licences et Matrice de Compatibilité

Document de référence juridique et technique pour le pipeline d'entraînement (`hassan312-god/teste`).
Date de dernière vérification : **2026-11-28**.

## 1. Principes directeurs

1. **Zéro licence inconnue** : Toute entrée dépourvue d'identifiant SPDX valide et vérifié est rejetée automatiquement par `build_dataset.py` et `tests/test_licenses.py`.
2. **Interdiction stricte des clauses Non-Commerciales et No-Derivatives** : Les licences `CC-BY-NC-*`, `CC-BY-ND-*`, propriétaires ou issues de conditions d'utilisation interdisant l'entraînement de modèles concurrents (ex. sorties synthétiques d'API propriétaires non autorisées) sont bloquées.
3. **Traçabilité granulaire** : Chaque ligne du dataset final (`jsonl` / `parquet`) conserve son `source_id` et son `spdx_license`, agrégés dans `manifest.json`.

## 2. Matrice de compatibilité des licences autorisées

| Identifiant SPDX | Nom complet | Entraînement LLM | Usage commercial du modèle | Redistribution du Dataset | Obligations impératives |
|---|---|---|---|---|---|
| `CC0-1.0` | Creative Commons Zero v1.0 Universal | Autorisé | Autorisé | Autorisé (toute licence) | Aucune (retrait recommandé des marques tiers type Gutenberg). |
| `Etalab-2.0` | Licence Ouverte / Open Licence 2.0 | Autorisé | Autorisé | Autorisé | Mentionner la paternité (source + date de mise à jour). Compatible `CC-BY-4.0`. |
| `CC-BY-4.0` | Creative Commons Attribution 4.0 | Autorisé | Autorisé | Autorisé | Créditer l'auteur, fournir un lien vers la licence et indiquer si des modifications ont été effectuées. |
| `ODC-By-1.0` | Open Data Commons Attribution v1.0 | Autorisé | Autorisé | Autorisé | Attribution de la base de données dans la documentation (`DATA_CARD.md` / `NOTICE`). |
| `MIT` | MIT License | Autorisé | Autorisé | Autorisé | Conserver la notice de copyright et le texte de la licence dans les métadonnées. |
| `BSD-3-Clause` | BSD 3-Clause "New" or "Revised" | Autorisé | Autorisé | Autorisé | Conserver le copyright, ne pas utiliser le nom des contributeurs pour la promotion. |
| `Apache-2.0` | Apache License 2.0 | Autorisé | Autorisé | Autorisé | Conserver les notices de copyright, la licence et le fichier `NOTICE` s'il existe. |
| `CC-BY-SA-4.0` | Creative Commons Attribution-ShareAlike 4.0 | Autorisé | Autorisé (poids) / Conditionnel (corpus) | **Sous CC-BY-SA-4.0 uniquement** | Attribution + **Share-Alike** sur toute redistribution publique du corpus texte dérivé. Isoler dans une partition dédiée si un dataset purement permissif (sans SA) est publié. |

## 3. Licences explicitement interdites (Deny-list)

| Identifiant / Catégorie | Raison du rejet |
|---|---|
| `CC-BY-NC-4.0` / `CC-BY-NC-SA-4.0` | Interdit tout usage commercial du dataset et expose le modèle entraîné à un risque juridique majeur. |
| `CC-BY-ND-4.0` | Interdit les œuvres dérivées et transformations (nettoyage, tokenisation redistribuée). |
| `GPL-3.0-only` / `AGPL-3.0-only` | Effet copyleft fort incompatible avec le mélange de code sous licences permissives sans isolation stricte. |
| `UNLICENSED` / `NONE` / `UNKNOWN` | Droit d'auteur par défaut : tous droits réservés, reproduction et redistribution interdites. |

## 4. Règles d'application technique dans le pipeline

- **Liste blanche recommandée dans `configs/pipeline.yaml`** :
  ```yaml
  allowed_licenses:
    - "CC0-1.0"
    - "Etalab-2.0"
    - "CC-BY-4.0"
    - "ODC-By-1.0"
    - "MIT"
    - "BSD-3-Clause"
    - "Apache-2.0"
    - "CC-BY-SA-4.0"
  ```
- **Gestion du nettoyage Project Gutenberg (`CC0-1.0`)** : Conformément à la politique officielle de Project Gutenberg, si la licence `CC0-1.0` (sans restriction de marque) est revendiquée, le nettoyeur doit purger les en-têtes/pieds de page contenant la marque déposée `"Project Gutenberg"` ou conserver les conditions complètes de licence Gutenberg.
- **Conformité TDM (Text and Data Mining - Directive UE 2019/790 Art. 4)** : Pour les sources issues du web (`ODC-By-1.0`), toute collecte directe vérifie l'absence d'opposition lisible par machine (`robots.txt`, en-têtes `X-Robots-Tag: noai`, ou `tdmrep.json`).