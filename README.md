# Pipeline de donnees d'entrainement

Collecte tracee, nettoyage, scrub PII, deduplication, dataset JSONL + `manifest.json` reproductible.

## Demarrage (5 commandes)

```bash
python3.11 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
python scripts/run_pipeline.py --sample
python -m pytest -q --cov=scripts --cov-report=term-missing --cov-fail-under=85
ruff check scripts tests && mypy scripts
```

Sortie de l'exemple : `data/sample_out/dataset.jsonl` et `data/sample_out/manifest.json`.

## Utilisation sur vos donnees

```bash
python scripts/fetch_sources.py                       # telecharge les echantillons actifs + SHA-256
python scripts/run_pipeline.py --input mon_corpus.jsonl --output data/processed
```

Format d'entree : une ligne JSON `{"text": "...", "source_id": "<id de SOURCES.md>"}`.
La licence est toujours attribuee depuis `SOURCES.md`, jamais depuis l'entree.

## Limites connues

- `fetch_sources.py` telecharge des echantillons bruts ; l'extraction vers JSONL demande un adaptateur par source (non fourni).
- Sources Gutenberg, Europarl, KL3M et The Stack desactivees (voir `disabled_sources` dans `configs/pipeline.yaml`) tant que la base juridique n'est pas documentee.
- Le scrub PII est base sur regex et validateurs ; il ne garantit pas l'anonymat du corpus. Les tests prouvent uniquement la disparition des marqueurs synthetiques de la fixture.

## Validation reelle

La CI (`.github/workflows/ci.yml`) execute ruff, mypy, le pipeline `--sample` puis pytest avec couverture >= 85 % et publie les journaux bruts en artefact `test-evidence`. Coller ces journaux dans `_cortex/test_report.md`.