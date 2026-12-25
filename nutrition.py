"""Arithmetic over the supplied ingredient catalog; no guessed food weights."""
import json
import math
from functools import lru_cache
from app_paths import resource_path

NUTRIENTS = ('calories', 'protein', 'fat', 'carbs')

def number(value, label, positive=False):
    try:
        value = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f'{label} must be a number') from exc
    if not math.isfinite(value) or value < 0 or (positive and value == 0):
        raise ValueError(f'{label} must be finite and ' + ('positive' if positive else 'non-negative'))
    return value

def nutrient_values(item):
    values = {}
    for key in NUTRIENTS:
        source = item.get('carbs', item.get('carbohydrates')) if key == 'carbs' else item.get(key)
        if source is None:
            raise ValueError(f'Missing {key} for {item.get("name", "ingredient")}')
        values[key] = number(source, key)
    return values

def load_catalog(path=None):
    with open(path or resource_path('PartA_ingredient.json'), encoding='utf-8') as file:
        data = json.load(file)
    result = {}
    for category, items in data.items():
        for item in items:
            row = dict(item, category=category)
            row.update(nutrient_values(row))
            row['quantity'] = number(row['quantity'], 'Reference quantity', positive=True)
            row['unit'] = str(row['unit']).strip().lower()
            result[row['name']] = row
    return result

@lru_cache(maxsize=1)
def default_catalog():
    return load_catalog()

def portion_multiplier(quantity, unit, basis_quantity, basis_unit):
    quantity = number(quantity, 'Quantity')
    basis_quantity = number(basis_quantity, 'Reference quantity', positive=True)
    unit, basis_unit = str(unit).strip().lower(), str(basis_unit).strip().lower()
    if unit != basis_unit:
        # Only exact metric changes within the same dimension are supported.
        metric = {'g': ('mass', 1), 'kg': ('mass', 1000),
                  'ml': ('volume', 1), 'l': ('volume', 1000)}
        if unit not in metric or basis_unit not in metric or metric[unit][0] != metric[basis_unit][0]:
            raise ValueError(f'Cannot convert {unit} to {basis_unit} without an ingredient-specific reference. Use {basis_unit}.')
        quantity *= metric[unit][1] / metric[basis_unit][1]
    return quantity / basis_quantity

def ingredient_nutrition(item, catalog=None, rounded=True):
    catalog = default_catalog() if catalog is None else catalog
    reference = catalog.get(item.get('name'))
    if reference is None:
        if item.get('nutrition_basis_quantity') is None or not item.get('nutrition_basis_unit'):
            raise ValueError(f'No reference portion for {item.get("name", "ingredient")}')
        reference = dict(item, quantity=item['nutrition_basis_quantity'], unit=item['nutrition_basis_unit'])
    factor = portion_multiplier(item.get('quantity', 0), item.get('unit', reference['unit']),
                                reference['quantity'], reference['unit'])
    result = {key: value * factor for key, value in nutrient_values(reference).items()}
    return {key: round(value, 2) for key, value in result.items()} if rounded else result

def total_nutrition(ingredients, catalog=None):
    totals = dict.fromkeys(NUTRIENTS, 0.0)
    for item in ingredients:
        for key, value in ingredient_nutrition(item, catalog, rounded=False).items():
            totals[key] += value
    return {key: round(value, 2) for key, value in totals.items()}

