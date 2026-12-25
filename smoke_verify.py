"""Developer verification using actual Tk widgets and synthetic local records."""
import json
import os
import traceback
from pathlib import Path

def run(report_path):
    if not os.environ.get('DISHCOVERY_DATA_DIR'):
        raise RuntimeError('Set DISHCOVERY_DATA_DIR to an isolated test directory.')
    import tkinter as tk
    from tkinter import messagebox
    from app_paths import initialize_storage, resource_path
    from nutrition import load_catalog
    initialize_storage()
    outcomes = []
    dialogs = []
    app = None
    login = None
    old_loop = tk.Tk.mainloop
    originals = {name: getattr(messagebox, name) for name in ('showinfo', 'showwarning', 'showerror')}
    tk.Tk.mainloop = lambda self, *args, **kwargs: self.update_idletasks()
    for name in originals:
        setattr(messagebox, name, lambda *args, _kind=name, **kwargs: dialogs.append((_kind, args)))
    def check(condition, label):
        if not condition: raise AssertionError(label)
        outcomes.append(label)
    try:
        import a_mainRun as entry
        from aPg3_edit import Recipe
        login = entry.loginRegister()
        login.regUsername_var.set('nutrition_test')
        login.regPw_var.set('demo_only_123')
        login.registerFunc()
        check(login.readUsers().get('nutrition_test') == 'demo_only_123', 'registration')
        real_setup = entry.setup
        created = []
        def setup_capture():
            result = real_setup()
            created.append(result)
            return result
        entry.setup = setup_capture
        login.loginUsername_var.set('nutrition_test')
        login.loginPw_var.set('demo_only_123')
        login.loginFunc()
        entry.setup = real_setup
        app = created[0]
        check(True, 'login and main-window construction')
        editor = app.editMenu_frame
        editor.open_recipe_organizer()
        catalog = load_catalog()
        recipe_name = 'Nutrition Demo \u6d4b\u8bd5'
        choices = [('White Rice', 100), ('Butter', 1), ('Garlic', 3), ('Egg', 2)]
        expected = dict.fromkeys(('calories', 'protein', 'fat', 'carbs'), 0.0)
        for name, quantity in choices:
            reference = catalog[name]
            editor.recipe_ingredient_var.set(name)
            editor.update_ingredient_unit()
            check(editor.recipe_unit_var.get() == reference['unit'], 'unit selector: '+name)
            editor.recipe_quantity_var.set(quantity)
            editor.add_ingredient_to_recipe()
            for key in expected:
                expected[key] += reference[key] * quantity / reference['quantity']
        expected = {key: round(value, 2) for key, value in expected.items()}
        check(expected['calories'] == 401, 'independent reference-portion calorie example')
        for key, value in expected.items():
            check(float(editor.recipe_nutrition_vars[key].get().split()[0]) == value, 'editor nutrient: '+key)
        editor.recipe_name_var.set(recipe_name)
        editor.recipe_category_var.set('Main Course')
        editor.recipe_remarks_text.insert('1.0', 'Synthetic arithmetic verification')
        editor.save_current_recipe()
        saved = json.loads(Path('recipes.json').read_text(encoding='utf-8'))['nutrition_test'][recipe_name]
        check(len(saved['ingredients']) == 4, 'recipe saved')
        check(all('nutrition_basis_quantity' in item and 'nutrition_basis_unit' in item for item in saved['ingredients']), 'reference portion metadata persisted')
        restored = Recipe.from_dict(saved)
        check(restored.calculate_total_nutrition() == expected, 'model save/reload equality')
        viewer = app.recipeMenu_frame
        viewer.on_show()
        check(viewer.recipes[0]['name'] == recipe_name, 'Unicode recipe name round-trip')
        viewer.display_recipe(saved)
        for key, value in expected.items():
            check(float(viewer.recipe_nutrition_vars[key].get().split()[0]) == value, 'viewer nutrient: '+key)
        editor.load_data()
        check(editor.recipes[0].calculate_total_nutrition() == expected, 'editor reload equality')
        editor.open_weekly_recorder()
        date = next(iter(editor.day_meal_vars))
        editor.day_meal_vars[date]['Breakfast'].set(recipe_name)
        editor.save_weekly_plan()
        check(any(log.recipe_name == recipe_name for log in editor.meal_logs), 'weekly meal save')
        editor.view_cooking_history()
        check(len(editor.history_tree.get_children()) >= 1, 'cooking history display')
        shop = app.shopList_frame
        shop.selectRecipe()
        shop.recipe_vars[recipe_name].set(True)
        shop.generate_list()
        shop.save_generated_list()
        check(len(shop.generated_items) == 4, 'shopping list generation/save')
        check(all(resource_path('imgstore/'+name).is_file() for name in
                  ('icon.png', 'recipeIcon.png', 'editIcon.png', 'igdIcon.png', 'shoppingIcon.png')), 'all bundled images available')
        before = Path('recipes.json').read_bytes()
        initialize_storage()
        check(Path('recipes.json').read_bytes() == before, 'storage initialization preserves existing recipes')
        check(not any(kind in ('showerror','showwarning') for kind, _ in dialogs), 'no unexpected warning/error dialogs')
        result = {'passed': True, 'checks': outcomes, 'expected_nutrition': expected, 'dialogs': dialogs}
    except Exception:
        result = {'passed': False, 'checks': outcomes, 'error': traceback.format_exc(), 'dialogs': dialogs}
    finally:
        if app:
            app.allPage.destroy()
        elif login:
            try: login.start.destroy()
            except tk.TclError: pass
        tk.Tk.mainloop = old_loop
        for name, callback in originals.items(): setattr(messagebox, name, callback)
    target = Path(report_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(result, indent=2), encoding='utf-8')
    return result['passed']

