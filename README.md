# Pipeline de données d'entraînement

Collecte tracée, nettoyage, scrub PII, déduplication, et production d'un dataset JSONL accompagné d'un `manifest.json` reproductible.

## Fonctionnalités

- Collecte tracée des sources, avec téléchargement d'échantillons et vérification SHA-256.
- Nettoyage des textes.
- Scrub PII par expressions régulières et validateurs.
- Déduplication.
- Export en dataset JSONL et `manifest.json`.

## Technologies

- Python 3.11
- pytest (couverture minimale de 85 %)
- ruff
- mypy
- GitHub Actions (CI)

## Installation

```bash
git clone https://github.com/hassan312-god/teste.git
cd teste
```

## Démarrage (5 commandes)

```bash
python3.11 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
python scripts/run_pipeline.py --sample
python -m pytest -q --cov=scripts --cov-report=term-missing --cov-fail-under=85
ruff check scripts tests && mypy scripts
```

Sorties de l'exemple : `data/sample_out/dataset.jsonl` et `data/sample_out/manifest.json`.

## Utilisation sur vos données

```bash
python scripts/fetch_sources.py                       # télécharge les échantillons actifs + SHA-256
python scripts/run_pipeline.py --input mon_corpus.jsonl --output data/processed
```

**Format d'entrée** : une ligne JSON par enregistrement.

```json
{"text": "...", "source_id": "<id de SOURCES.md>"}
```

La licence est toujours attribuée depuis `SOURCES.md`, jamais depuis l'entrée.

## Limites connues

- `fetch_sources.py` télécharge des échantillons bruts. L'extraction vers JSONL nécessite un adaptateur par source, non fourni.
- Les sources Gutenberg, Europarl, KL3M et The Stack sont désactivées (voir `disabled_sources` dans `configs/pipeline.yaml`) tant que la base juridique n'est pas documentée.
- Le scrub PII repose sur des regex et des validateurs. Il ne garantit pas l'anonymat du corpus. Les tests prouvent uniquement la disparition des marqueurs synthétiques de la fixture.

## Validation réelle

La CI (`.github/workflows/ci.yml`) exécute ruff, mypy, le pipeline `--sample`, puis pytest avec une couverture ≥ 85 %. Elle publie les journaux bruts dans l'artefact `test-evidence`. Ces journaux doivent être copiés dans `_cortex/test_report.md`.

## Structure

```
.github/
configs/
docs/
scripts/
tests/
training/
.gitignore
.gitkeep
README.md
pyproject.toml
requirements-dev.txt
requirements.txt