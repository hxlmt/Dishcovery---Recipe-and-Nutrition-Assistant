import json,os,pathlib,sys,unittest
ROOT=pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT));os.chdir(ROOT)
from aPg3_edit import Ingredient
from aPg2_recipe import recipeMenu

class NutritionRegressionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data=json.loads((ROOT/'PartA_ingredient.json').read_text(encoding='utf-8'))
        cls.catalog={item['name']:dict(item,category=category) for category,items in data.items() for item in items}
    def test_each_catalog_reference_portion(self):
        for name,item in self.catalog.items():
            with self.subTest(ingredient=name):
                result=Ingredient.from_dict(item).calculate_nutrition()
                for key in ('calories','protein','fat','carbs'):
                    self.assertAlmostEqual(result[key],item.get(key,item.get('carbohydrates',0)),places=2)
    def test_viewer_white_rice_carbohydrate(self):
        viewer=recipeMenu.__new__(recipeMenu);viewer.ingredients_file=str(ROOT/'PartA_ingredient.json')
        viewer.available_ingredients={};viewer.load_ingredients()
        self.assertAlmostEqual(viewer.calculate_nutrition([{'name':'White Rice','quantity':100,'unit':'g'}])['carbs'],28)
    def test_butter_one_tablespoon(self):
        self.assertAlmostEqual(Ingredient.from_dict(self.catalog['Butter']).calculate_nutrition()['calories'],102)
    def test_garlic_three_pieces(self):
        self.assertAlmostEqual(Ingredient.from_dict(self.catalog['Garlic']).calculate_nutrition()['calories'],13)
    def test_reference_scaling_and_roundtrip(self):
        for name in ('White Rice','Butter','Garlic','Milk','Egg','Whole Wheat Bread'):
            data=dict(self.catalog[name]);data['quantity']*=2
            # Legacy saved recipes omit basis metadata: infer it from the bundled catalog.
            obj=Ingredient.from_dict(data)
            expected=round(self.catalog[name]['calories']*2,2)
            self.assertAlmostEqual(obj.calculate_nutrition()['calories'],expected)
            restored=Ingredient.from_dict(json.loads(json.dumps(obj.to_dict())))
            self.assertEqual(restored.calculate_nutrition(),obj.calculate_nutrition())
    def test_legacy_carbohydrate_alias(self):
        from nutrition import nutrient_values
        self.assertEqual(nutrient_values({'calories':10,'protein':1,'fat':0,'carbohydrates':2})['carbs'],2)
    def test_incompatible_units_rejected(self):
        from nutrition import ingredient_nutrition
        for name,unit in [('White Rice','piece'),('Butter','g'),('Egg','ml')]:
            with self.subTest(ingredient=name),self.assertRaises(ValueError):
                ingredient_nutrition({'name':name,'quantity':1,'unit':unit})
    def test_nonfinite_or_negative_quantity_rejected(self):
        from nutrition import ingredient_nutrition
        for quantity in (-1,float('nan'),float('inf')):
            with self.subTest(quantity=quantity),self.assertRaises(ValueError):
                ingredient_nutrition({'name':'White Rice','quantity':quantity,'unit':'g'})
    def test_exact_metric_units(self):
        from nutrition import ingredient_nutrition
        self.assertEqual(ingredient_nutrition({'name':'White Rice','quantity':0.1,'unit':'kg'})['carbs'],28)
    def test_unknown_ingredient_requires_reference(self):
        from nutrition import ingredient_nutrition
        with self.assertRaises(ValueError):ingredient_nutrition({'name':'No catalog entry','quantity':1,'unit':'piece'})
        with self.assertRaises(ValueError):
            Ingredient.from_dict({'name':'No catalog entry','quantity':100,'unit':'g',
                                  'calories':10,'protein':1,'fat':0,'carbs':2}).calculate_nutrition()
    def test_round_only_after_summing(self):
        from aPg3_edit import Recipe
        row=dict(self.catalog['White Rice'],quantity=0.01)
        result=Recipe('Fractional test',ingredients=[Ingredient.from_dict(row) for _ in range(3)]).calculate_total_nutrition()
        self.assertEqual(result['calories'],0.04)
        self.assertEqual(result['carbs'],0.01)

if __name__=='__main__':unittest.main(verbosity=2)

