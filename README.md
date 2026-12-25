# Dishcovery - Recipe and Nutrition Assistant

A Python/Tkinter desktop application for managing recipes, inspecting ingredient nutrition, recording weekly meals and generating shopping lists.

## Run the Windows app

Download Recipe-Nutrition-Assistant-Windows-x64.zip from the repository's Releases, extract it, and double-click **Dishcovery.exe**. No Python or pip installation is needed for the packaged application.

Register a local account on first use. No user accounts or passwords are bundled.

## Features

- Local registration, login and logout.
- Recipe creation, editing, deletion, search and category filtering.
- Ingredient catalog with the supplied reference quantity, unit and nutrition.
- Consistent calories, protein, fat and carbohydrate totals across editor, viewer and saved/reloaded models.
- Current-week breakfast/lunch/dinner records and cooking history.
- Shopping lists generated from saved recipes, checklist items and list management.
- JSON persistence between application launches.

## Run from source

Requires **Python 3.12+ with Tkinter**. The application uses the Python standard library; no third-party runtime pip packages are needed.

```text
python -m tkinter
python a_mainRun.py
```

The app resolves images and the catalog relative to its own files, so it can be launched from another working directory. Writable source data is created beside a_mainRun.py.

## Nutrition calculation

Catalog nutrient values describe the catalog's **quantity and unit**, not an assumed universal 100g portion.

```text
recipe ingredient nutrients =
catalog nutrients × selected quantity / catalog reference quantity
```

The selected and reference units must match or have a supported exact metric conversion within the same dimension.

Examples from the supplied catalog:

| Catalog portion | Calculation example |
| --- | --- |
| White Rice: 100 g | 100 g retains the catalog's 28 g carbohydrates |
| Butter: 1 tbsp | 1 tbsp retains the catalog's 102 kcal |
| Garlic: 3 pieces | 3 pieces retain the catalog's 13 kcal |
| Bacon: 2 slices | 2 slices retain the catalog's reference nutrient values |

- Both carbs and the legacy carbohydrates key are accepted. New records use carbs.
- The editor restricts new ingredient units to the catalog unit.
- There is no guessed conversion between grams, pieces, tablespoons or liquid volume.
- Incompatible legacy units produce a visible warning/N/A instead of silently incorrect totals. Remove and re-add those rows using the catalog unit.
- New saved ingredient records include reference-portion metadata.
- For catalog ingredients, the current bundled catalog is the common calculation reference in all screens.
- Nutrients are summed before final two-decimal rounding.

The supplied catalog values themselves were not independently verified. These are software arithmetic checks, not dietary or medical advice.

## Storage

| Run mode | Writable data location |
| --- | --- |
| Source | Folder containing a_mainRun.py |
| Windows EXE | %LOCALAPPDATA%/Dishcovery |

The app creates users.json, recipes.json, meal_logs.json and shopping_list.json only when missing. Existing files are preserved. The ingredient catalog and images are bundled resources, separate from user data.

Accounts are local demonstration accounts with plaintext JSON passwords; do not reuse an important password. Back up the four data files before migrating or manually editing them.

Developers can set DISHCOVERY_DATA_DIR to use an isolated test data folder.

## Build the EXE

Use **native Windows CPython 3.12+**, including Tcl/Tk, rather than MSYS2 Python.

```text
build_windows.bat
```

This installs the build-only PyInstaller dependency and creates dist/Dishcovery.exe. Application use from source does not require PyInstaller.

## Verification

```text
python -m unittest discover -s tests -v
python tests/run_gui_smoke.py
```

The GUI smoke test uses temporary synthetic records, actual Tk widgets and application callbacks; it replaces blocking dialogs/mainloop for automation. See [test details](docs/TEST-RESULTS.md).

## Project files

- a_mainRun.py: startup, login and navigation.
- aPg1_main.py: main menu.
- aPg2_recipe.py: recipe viewer.
- aPg3_edit.py: recipe models, editor, weekly records and history.
- aPg4_igd.py: ingredient browser.
- aPg5_shopList.py: shopping-list operations.
- nutrition.py: shared reference-portion calculation.
- app_paths.py: bundled resources and writable storage.
- globalData.py: shared user state and appearance settings.
- PartA_ingredient.json and imgstore/: bundled catalog and images.
- smoke_verify.py and tests/: verification support.
- [UPLOAD-STEPS.md](UPLOAD-STEPS.md): repository update and data migration steps.

## Known limits

The main window remains fixed at 1000 by 600 pixels. Weekly recording opens the current week. Cross-platform visual compatibility and every invalid-data combination have not been certified. Unknown or incompatible legacy ingredient references need manual correction. The Windows package has not been tested on a separate clean Windows installation.

