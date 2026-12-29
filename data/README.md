# Datasets

Data extracted from [Ten Mega Predictions for Technology](https://doi.org/10.5281/zenodo.25754688).

All files are UTF-8 CSV. Row counts exclude the header. Multiple identifiers within a cell are separated by semicolons. The published paper contains two tables and no charts; both tables are included below.

| File | Rows | Feeds | Source | Units |
|---|---:|---|---|---|
| `predictions.csv` | 10 | Sections 2–11: the ten predictions | Mamun (2026), Ten Mega Predictions for Technology, https://doi.org/10.5281/zenodo.25754688, Sections 2–11 and Notes | number: prediction identifier; horizon: calendar years; other columns: text |
| `references.csv` | 50 | References | Mamun (2026), Ten Mega Predictions for Technology, https://doi.org/10.5281/zenodo.25754688, References | Bibliographic identifiers; year: calendar year |
| `notes.csv` | 76 | Notes | Mamun (2026), Ten Mega Predictions for Technology, https://doi.org/10.5281/zenodo.25754688, Notes | Bibliographic note identifiers |
| `table1_themes.csv` | 12 | Table 1 | Thematic publication list of 24 December 2026; Mamun (2026), Ten Mega Predictions for Technology, https://doi.org/10.5281/zenodo.25754688, Table 1 | works: count of listed works |
| `table2_prediction_horizons.csv` | 10 | Table 2 | Mamun (2026), Ten Mega Predictions for Technology, https://doi.org/10.5281/zenodo.25754688, Table 2 | horizon: calendar years |

## Notes

- `predictions.csv`: Counter-arguments are taken from the section “Counter-argument and failure mode”. Supporting KSCCN DOIs include all KSCCN works cited in that prediction's notes, across all six subsections. Superscript note markers were removed from the prediction text and recorded in the notes column.
- `references.csv`: Two references have no DOI: the 2021 book on blockchains (identified by ISBN in its reference) and the revised final text of a declaration circulated to partners. Their DOI cells are empty.
- `notes.csv`: Notes 1 and 76 cite the thematic publication list; note 76 also cites the Zenodo publication register. Neither is linked to an individual bibliography entry.

## Rebuild

```bash
pip install python-docx
python3 data/build_datasets.py
```

The link between numbered notes and bibliography entries is stored in source/note_reference_map.json.

Licence: CC BY 4.0.
