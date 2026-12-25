# Update the GitHub repository

1. Back up your local users.json, recipes.json, meal_logs.json and shopping_list.json before updating.
2. Extract Recipe-GitHub-Upload.zip.
3. Upload its contents into the repository root, replacing matching files. Include all Python modules, PartA_ingredient.json, imgstore/, README files, tests/ and docs/.
4. Keep existing user JSON data locally. This source ZIP deliberately excludes the four writable data files; the application creates missing files without overwriting existing ones.
5. If user data files are currently tracked in Git, remove them from tracking after keeping a local backup:

```bash
git rm --cached --ignore-unmatch users.json recipes.json meal_logs.json shopping_list.json
```

This command preserves local files. It does not remove their contents from old Git history.

6. Review and commit the source changes, then push. Do not commit build/, dist/, EXEs, virtual environments or test logs.
7. Upload Recipe-Nutrition-Assistant-Windows-x64.zip separately as a Release asset.

## Codespaces replacement

Upload Recipe-GitHub-Upload.zip into this repository's Codespace, then run:

```bash
cd "$(git rev-parse --show-toplevel)"
git status
python3 -m zipfile -e Recipe-GitHub-Upload.zip .
rm -- Recipe-GitHub-Upload.zip
git add -- *.py README.md README.txt .gitignore requirements-build.txt build_windows.bat UPLOAD-STEPS.md PartA_ingredient.json imgstore docs tests
git diff --cached --stat
git commit -m "Fix nutrition reference portions and add Windows packaging"
git push
```

Keep any pre-existing uncommitted changes before replacing files. Windows EXE packaging uses native Windows CPython, not Codespaces.

## Existing data and the EXE

Source runs save JSON files beside a_mainRun.py. The packaged EXE saves in %LOCALAPPDATA%/Dishcovery.

To migrate source data: close the app, back up both sets of data, and copy the four JSON files into %LOCALAPPDATA%/Dishcovery. Do not replace the bundled ingredient catalog with a user data file.

Legacy recipes with ingredients found in the catalog use the corrected reference portions automatically. If a saved recipe uses an incompatible unit, the app reports N/A and asks for a valid reference instead of guessing a food weight. Open the editor, remove the incompatible ingredient row, and re-add it with its catalog unit.

The bundled catalog's nutrient numbers are preserved; they have not been independently verified as dietary facts.

