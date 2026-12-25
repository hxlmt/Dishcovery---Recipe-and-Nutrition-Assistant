# Nutrition repair and Windows build verification

## Root causes

- The catalog uses carbs, but the viewer previously read carbohydrates and showed zero carbohydrates.
- The model/editor assumed 100g or 100ml references and one piece/slice, rather than the catalog's quantity/unit.
- Tablespoon values were multiplied by 15/100 even when the catalog values already described one tablespoon.
- Arbitrary unit choices allowed quantities without any known conversion to the reference portion.

Original tests reproduced these faults for White Rice, Butter, Garlic, Bacon and several oils/spreads. Catalog nutrient figures were not altered.

## Verification

Native Windows CPython 3.12.16, Tcl/Tk 8.6, PyInstaller 6.22.3.

- **11 unit/regression tests pass.** The catalog-reference test checks every ingredient's four nutrient values against its supplied reference portion.
- **26 programmatic GUI checkpoints pass** in source mode, including a non-ASCII recipe-name round trip.
- The frozen Windows EXE is verified using the same 26 checkpoints, with PATH restricted to Windows System32 and no PYTHONHOME/PYTHONPATH.
- Images and the bundled catalog are available from the frozen resources.
- Registration, login, editing, saving/reloading, weekly records and shopping-list creation use isolated synthetic data.
- JSON reads/writes explicitly use UTF-8, including the viewer and shopping-list storage.

GUI automation replaces modal message dialogs and the blocking Tk mainloop with test hooks, then exercises actual widgets and application callbacks. This is not a manual visual review of every screen.

## Independent arithmetic example

The GUI test adds White Rice 100g, Butter 1 tbsp, Garlic 3 pieces and Egg 2 pieces.

The supplied catalog's scaled totals are:

| Nutrient | Expected total |
| --- | --- |
| Calories | 401 kcal |
| Protein | 15.4 g |
| Fat | 21.8 g |
| Carbohydrates | 32.2 g |

Editor, viewer and the saved/reloaded recipe model agree.

Other regression checks cover the legacy carbohydrates alias, invalid quantities, incompatible units, exact metric conversions, unknown references and rounding only after summing.

## Storage and compatibility

Existing known-catalog recipes are interpreted using the corrected reference portion. Incompatible legacy units are reported instead of silently converted. New records persist reference-portion metadata.

The EXE stores user JSON files in %LOCALAPPDATA%/Dishcovery. Source runs keep them beside the Python entry point. Initialization creates missing files and preserves existing files. No test accounts, passwords or user recipe files are included in the delivery archives.

## Remaining limits

Nutrition numbers are supplied demo data, not independently verified dietary facts. Density, arbitrary gram-to-piece conversions, clinical usefulness and every malformed JSON combination were not validated.

A separate clean Windows installation was not tested. Unit and frozen results are included as JSON snapshots alongside this report. Other operating systems and visual layouts are not certified.

