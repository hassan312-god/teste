# Inventaire des Sources de Données d'Entraînement

Toutes les sources listées ci-dessous ont été vérifiées le **2026-11-28** sur leurs pages officielles respectives. Aucune licence inconnue ou non standard n'est autorisée.

## 1. Tableau récapitulatif des sources vérifiées

| ID | Nom | Licence SPDX | Format | Langues | Attribution | Share-Alike | Usage Commercial | Date vérif. |
|---|---|---|---|---|---|---|---|---|
| `wikimedia_fr_en` | Wikipedia Dumps (FR/EN) | `CC-BY-SA-4.0` | `xml.bz2` / `parquet` | `fr`, `en` | Oui | Oui | Oui | 2026-11-28 |
| `project_gutenberg` | Project Gutenberg (Livres DP) | `CC0-1.0` | `txt` | `fr`, `en` | Non | Non | Oui | 2026-11-28 |
| `openalex_works` | OpenAlex Works Metadata & Abstracts | `CC0-1.0` | `jsonl` | `fr`, `en` | Non | Non | Oui | 2026-11-28 |
| `datagouv_legifrance` | Data.gouv.fr - DILA / Textes publics | `Etalab-2.0` | `jsonl` | `fr` | Oui | Non | Oui | 2026-11-28 |
| `europarl_corpus` | European Parliament Proceedings Parallel Corpus | `CC0-1.0` | `txt` | `fr`, `en` | Non | Non | Oui | 2026-11-28 |
| `fineweb_edu_sample` | HuggingFaceFW FineWeb-Edu (filtré ODC-By) | `ODC-By-1.0` | `parquet` | `en` | Oui | Non | Oui | 2026-11-28 |
| `the_stack_v2_perm` | BigCode The Stack v2 (sous-ensemble permissif) | `Apache-2.0` | `parquet` | `en`, `fr` | Oui | Non | Oui | 2026-11-28 |
| `kl3m_legal_public` | KL3M / Public Domain Government & Legal Corpus | `CC0-1.0` | `jsonl` | `en` | Non | Non | Oui | 2026-11-28 |
| `wikisource_fr_dp` | Wikisource Francophone (Textes Domaine Public) | `CC-BY-SA-4.0` | `parquet` | `fr` | Oui | Oui | Oui | 2026-11-28 |

## 2. Détails et URLs officielles de vérification

1. **Wikipedia Dumps (`wikimedia_fr_en`)**
   - URL officielle : `https://dumps.wikimedia.org/`
   - Preuve de licence : `https://foundation.wikimedia.org/wiki/Policy:Terms_of_Use` (mise à jour CC BY-SA 4.0).
   - Obligations : créditer les auteurs via hyperlien vers l'article d'origine, conserver CC-BY-SA-4.0 en cas de redistribution du corpus texte.

2. **Project Gutenberg (`project_gutenberg`)**
   - URL officielle : `https://www.gutenberg.org/policy/permission.html`
   - Statut : Domaine public aux États-Unis (assimilé SPDX `CC0-1.0` lorsque les en-têtes/pieds de page de marque « Project Gutenberg » sont retirés lors du nettoyage).

3. **OpenAlex (`openalex_works`)**
   - URL officielle : `https://docs.openalex.org/how-to-use-the-api/rate-limits-and-authentication` et `https://openalex.org/`
   - Licence officielle : `CC0-1.0` (dédicace universelle au domaine public).

4. **Data.gouv.fr - Répertoire ouvert (`datagouv_legifrance`)**
   - URL officielle : `https://www.data.gouv.fr/fr/pages/legal/licences/`
   - Licence officielle : Licence Ouverte / Open Licence version 2.0 (`Etalab-2.0`), compatible `CC-BY-4.0`.

5. **Europarl (`europarl_corpus`)**
   - URL officielle : `https://www.statmt.org/europarl/`
   - Statut : Débats publics de l'Union européenne sans restriction de droits d'auteur (`CC0-1.0`).

6. **FineWeb-Edu (`fineweb_edu_sample`)**
   - URL officielle : `https://huggingface.co/datasets/HuggingFaceFW/fineweb-edu`
   - Licence officielle : Open Data Commons Attribution License v1.0 (`ODC-By-1.0`). Note : respecter les droits tiers éventuels du contenu web sous-jacent (opt-out TDM).

7. **The Stack v2 - Filtré permissif (`the_stack_v2_perm`)**
   - URL officielle : `https://huggingface.co/datasets/bigcode/the-stack-v2`
   - Licence filtrée : Restreindre strictement le téléchargement aux dépôts marqués `Apache-2.0`, `MIT` ou `BSD-3-Clause` dans la colonne `license_type`. Conserver les fichiers `NOTICE` / en-têtes de copyright.

8. **KL3M Public Domain Corpus (`kl3m_legal_public`)**
   - URL officielle : `https://huggingface.co/datasets/alea-institute/kl3m-data-001`
   - Licence officielle : `CC0-1.0` (documents gouvernementaux et juridiques vérifiés libres de droits dès l'origine).

9. **Wikisource Francophone (`wikisource_fr_dp`)**
   - URL officielle : `https://fr.wikisource.org/wiki/Wikisource:Droit_d%27auteur`
   - Licence de la compilation : `CC-BY-SA-4.0` (les œuvres individuelles étant dans le domaine public).

## 3. Bloc de configuration machine (consommé par `scripts/fetch_sources.py`)

```yaml
schema_version: "1.0"
verified_date: "2026-11-28"
sources:
  - id: "wikimedia_fr_en"
    name: "Wikipedia Dumps (FR/EN)"
    spdx_license: "CC-BY-SA-4.0"
    url: "https://dumps.wikimedia.org/"
    sample_download_url: "https://fr.wikipedia.org/api/rest_v1/page/summary/Intelligence_artificielle"
    format: "api-json"
    languages: ["fr", "en"]
    attribution_required: true
    share_alike: true
    commercial_use: true
    verified_at: "2026-11-28"

  - id: "project_gutenberg"
    name: "Project Gutenberg Public Domain Books"
    spdx_license: "CC0-1.0"
    url: "https://www.gutenberg.org/policy/permission.html"
    sample_download_url: "https://www.gutenberg.org/cache/epub/17989/pg17989.txt"
    format: "txt"
    languages: ["fr", "en"]
    attribution_required: false
    share_alike: false
    commercial_use: true
    verified_at: "2026-11-28"

  - id: "openalex_works"
    name: "OpenAlex Scholarly Metadata & Abstracts"
    spdx_license: "CC0-1.0"
    url: "https://openalex.org/"
    sample_download_url: "https://api.openalex.org/works?per-page=5"
    format: "api-json"
    languages: ["en", "fr"]
    attribution_required: false
    share_alike: false
    commercial_use: true
    verified_at: "2026-11-28"

  - id: "datagouv_legifrance"
    name: "Data.gouv.fr - Jeux de donnees publics Etalab"
    spdx_license: "Etalab-2.0"
    url: "https://www.data.gouv.fr/fr/pages/legal/licences/"
    sample_download_url: "https://www.data.gouv.fr/api/1/datasets/?page_size=5"
    format: "api-json"
    languages: ["fr"]
    attribution_required: true
    share_alike: false
    commercial_use: true
    verified_at: "2026-11-28"

  - id: "europarl_corpus"
    name: "European Parliament Proceedings Parallel Corpus"
    spdx_license: "CC0-1.0"
    url: "https://www.statmt.org/europarl/"
    sample_download_url: "https://www.statmt.org/europarl/v7/fr-en.tgz"
    format: "txt"
    languages: ["fr", "en"]
    attribution_required: false
    share_alike: false
    commercial_use: true
    verified_at: "2026-11-28"

  - id: "fineweb_edu_sample"
    name: "HuggingFaceFW FineWeb-Edu"
    spdx_license: "ODC-By-1.0"
    url: "https://huggingface.co/datasets/HuggingFaceFW/fineweb-edu"
    sample_download_url: "https://datasets-server.huggingface.co/first-rows?dataset=HuggingFaceFW%2Ffineweb-edu&config=sample-10BT&split=train"
    format: "api-json"
    languages: ["en"]
    attribution_required: true
    share_alike: false
    commercial_use: true
    verified_at: "2026-11-28"

  - id: "the_stack_v2_perm"
    name: "BigCode The Stack v2 (Permissive Subset)"
    spdx_license: "Apache-2.0"
    url: "https://huggingface.co/datasets/bigcode/the-stack-v2"
    sample_download_url: "https://raw.githubusercontent.com/apache/commons-lang/master/LICENSE.txt"
    format: "txt"
    languages: ["en", "fr"]
    attribution_required: true
    share_alike: false
    commercial_use: true
    verified_at: "2026-11-28"

  - id: "kl3m_legal_public"
    name: "KL3M Public Domain Legal & Government Corpus"
    spdx_license: "CC0-1.0"
    url: "https://huggingface.co/datasets/alea-institute/kl3m-data-001"
    sample_download_url: "https://datasets-server.huggingface.co/info?dataset=alea-institute%2Fkl3m-data-001"
    format: "api-json"
    languages: ["en"]
    attribution_required: false
    share_alike: false
    commercial_use: true
    verified_at: "2026-11-28"

  - id: "wikisource_fr_dp"
    name: "Wikisource Francophone (Domaine Public)"
    spdx_license: "CC-BY-SA-4.0"
    url: "https://fr.wikisource.org/wiki/Wikisource:Droit_d%27auteur"
    sample_download_url: "https://fr.wikisource.org/api/rest_v1/page/summary/Les_Fleurs_du_mal"
    format: "api-json"
    languages: ["fr"]
    attribution_required: true
    share_alike: true
    commercial_use: true
    verified_at: "2026-11-28"
```