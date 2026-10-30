import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from globalData import *
from aPg3_edit import editMenu

"""
Recipe viewer:
Display saved recipes with ingredients, nutrition facts, and cooking instructions.
"""
class recipeMenu(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.back_to_main_callback = None

        self.configure(bg=COLORS["bg"])
        
        # Current user from shared variables
        self.current_user = shareVar.currentUser
        self.recipes_file = "recipes.json"
        self.ingredients_file = "PartA_ingredient.json"
        
        # Variables for recipe data
        self.selected_recipe = None
        self.recipes = []
        self.filtered_recipes = [] 
        self.available_ingredients = {}  # For nutrition calculation
        
        # Meal category filter variable
        self.category_filter_var = tk.StringVar(value="All Categories")
        
        # Category display variable
        self.recipe_category_var = tk.StringVar(value="")
        
        # Nutrition variables for recipe display
        self.recipe_nutrition_vars = {
            "calories": tk.StringVar(value="0 kcal"),
            "protein": tk.StringVar(value="0 g"),
            "fat": tk.StringVar(value="0 g"),
            "carbs": tk.StringVar(value="0 g")
        }
        
        self.create_ui()

    def refresh(self):
        # Reload recipes and clear display
        self.load_recipes()
        self.clear_recipe_display()

    def on_show(self):
        # Called when page becomes visible - load data and refresh display
        self.load_ingredients()
        self.refresh()

        if not self.recipes:
            messagebox.showinfo(
                "No Recipes",
                "You have not added any recipes yet."
            )

    def load_ingredients(self):
        # Load ingredients data from JSON file for nutrition calculation
        try:
            if os.path.exists(self.ingredients_file):
                with open(self.ingredients_file, 'r') as f:
                    ingredients_data = json.load(f)
                
                # Transform data structure for quick lookup by ingredient name
                for category, items in ingredients_data.items():
                    for item in items:
                        if isinstance(item, dict):
                            self.available_ingredients[item.get("name", "")] = {
                                "calories": item.get("calories", 0),
                                "protein": item.get("protein", 0),
                                "fat": item.get("fat", 0),
                                "carbs": item.get("carbohydrates", 0)
                            }
        except Exception as e:
            print(f"Error loading ingredients: {e}")
    
    def set_back_callback(self, callback):
        # Set callback function for returning to main menu
        self.back_to_main_callback = callback

    def create_ui(self):
        # Create the user interface layout with recipe list and details panels
        # Header section with title and back button
        header_frame = tk.Frame(self, bg=COLORS["bg"])
        header_frame.pack(fill=tk.X, pady=10)
        
        title_label = tk.Label(header_frame,
                              text="📖 My Recipes",
                              font=FONTS["title"],
                              bg=COLORS["bg"],
                              fg=COLORS["primary"])
        title_label.pack(side=tk.LEFT, padx=20)
        
        back_btn = tk.Button(header_frame,
                           text="← Back",
                           bg=COLORS["primary"],
                           fg=COLORS["text_dark"],
                           font=FONTS["button"],
                           relief="flat",
                           command=self.go_back)
        back_btn.pack(side=tk.RIGHT, padx=20)
        
        # Main content area with left and right panels
        content_frame = tk.Frame(self, bg=COLORS["bg"])
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Left panel - Recipe list with search functionality
        left_panel = tk.LabelFrame(content_frame,
                                  text="My Recipes",
                                  bg=COLORS["card"],
                                  fg=COLORS["primary"],
                                  font=FONTS["heading"],
                                  relief="solid",
                                  borderwidth=2)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        # Search and filter frame
        filter_frame = tk.Frame(left_panel, bg=COLORS["card"])
        filter_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Search entry
        search_label = tk.Label(filter_frame,
                text="🔍 Search:",
                bg=COLORS["card"],
                fg=COLORS["text_light"],
                font=FONTS["body"])
        search_label.pack(side=tk.LEFT)
        
        self.search_var = tk.StringVar()
        search_entry = tk.Entry(filter_frame,
                              textvariable=self.search_var,
                              bg=COLORS["input_bg"],
                              fg=COLORS["text_light"],
                              font=FONTS["body"],
                              width=15)
        search_entry.pack(side=tk.LEFT, padx=(5, 15))
        search_entry.bind("<KeyRelease>", self.filter_recipes)
        
        # Category filter
        category_label = tk.Label(filter_frame,
                text="Category:",
                bg=COLORS["card"],
                fg=COLORS["text_light"],
                font=FONTS["body"])
        category_label.pack(side=tk.LEFT, padx=(0, 5))
        
        # Get RECIPE_CATEGORIES from global data
        recipe_categories = ["All Categories"] + RECIPE_CATEGORIES
        category_combo = ttk.Combobox(filter_frame,
                                    textvariable=self.category_filter_var,
                                    values=recipe_categories,
                                    state="readonly",
                                    width=14,
                                    font=FONTS["body"])
        category_combo.pack(side=tk.LEFT)
        category_combo.bind("<<ComboboxSelected>>", lambda e: self.filter_recipes())
        
        # Recipe listbox with scrollbar
        list_frame = tk.Frame(left_panel, bg=COLORS["card"])
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        self.recipe_listbox = tk.Listbox(list_frame,
                                        bg=COLORS["list_bg"],
                                        fg=COLORS["text_light"],
                                        selectbackground=COLORS["primary"],
                                        font=FONTS["body"],
                                        height=25, width=10)
        
        scrollbar = tk.Scrollbar(list_frame, orient=tk.VERTICAL)
        self.recipe_listbox.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.recipe_listbox.yview)
        
        self.recipe_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.recipe_listbox.bind('<<ListboxSelect>>', self.on_recipe_select)
        
        # Right panel - Recipe details display
        right_panel = tk.LabelFrame(content_frame,
                                   text="Recipe Details",
                                   bg=COLORS["card"],
                                   fg=COLORS["primary"],
                                   font=FONTS["heading"],
                                   relief="solid",
                                   borderwidth=2)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Recipe name display section
        name_frame = tk.Frame(right_panel, bg=COLORS["card"])
        name_frame.pack(fill=tk.X, padx=10, pady=(10, 5))
        
        tk.Label(name_frame,
                text="Recipe:",
                bg=COLORS["card"],
                fg=COLORS["primary"],
                font=FONTS["heading"]).pack(side=tk.LEFT)
        
        self.recipe_name_label = tk.Label(name_frame,
                                         text="Select a recipe",
                                         bg=COLORS["card"],
                                         fg=COLORS["text_light"],
                                         font=FONTS["heading"])
        self.recipe_name_label.pack(side=tk.LEFT, padx=10)
        
        # Recipe category display
        category_display_frame = tk.Frame(right_panel, bg=COLORS["card"])
        category_display_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        tk.Label(category_display_frame,
                text="Category:",
                bg=COLORS["card"],
                fg=COLORS["text_light"],
                font=FONTS["body"]).pack(side=tk.LEFT)
        
        self.category_display_label = tk.Label(category_display_frame,
                                              textvariable=self.recipe_category_var,
                                              bg=COLORS["card"],
                                              fg=COLORS["text_light"],
                                              font=FONTS["body"])
        self.category_display_label.pack(side=tk.LEFT, padx=10)
        
        # Recipe information (creation date only)
        info_frame = tk.Frame(right_panel, bg=COLORS["card"])
        info_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        date_frame = tk.Frame(info_frame, bg=COLORS["card"])
        date_frame.pack(side=tk.LEFT)
        
        tk.Label(date_frame,
                text="Created:",
                bg=COLORS["card"],
                fg=COLORS["text_light"],
                font=FONTS["body"]).pack(side=tk.LEFT)
        
        self.date_label = tk.Label(date_frame,
                                  text="",
                                  bg=COLORS["card"],
                                  fg=COLORS["text_light"],
                                  font=FONTS["body"])
        self.date_label.pack(side=tk.LEFT, padx=5)
        
        top_row_frame = tk.Frame(right_panel, bg=COLORS["card"])
        top_row_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        top_row_frame.columnconfigure(0, weight=1)  
        
        # Ingredients section (left side of top row)
        ingredients_frame = tk.LabelFrame(top_row_frame,
                                         text="Ingredients",
                                         bg=COLORS["card"],
                                         fg=COLORS["text_light"],
                                         font=FONTS["body"])
        ingredients_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        
        self.ingredients_text = tk.Text(ingredients_frame,
                                       bg=COLORS["list_bg"],
                                       fg=COLORS["text_light"],
                                       font=FONTS["body"],
                                       height=8,
                                       wrap=tk.WORD,
                                       state=tk.DISABLED)
        
        scrollbar_ing = tk.Scrollbar(ingredients_frame)
        self.ingredients_text.config(yscrollcommand=scrollbar_ing.set)
        scrollbar_ing.config(command=self.ingredients_text.yview)
        
        self.ingredients_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_ing.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Nutrition Information section (right side of top row)
        nutrition_frame = tk.LabelFrame(top_row_frame,
                                       text="Nutrition Information",
                                       bg=COLORS["card"],
                                       fg=COLORS["text_light"],
                                       font=FONTS["body"])
        nutrition_frame.grid(row=0, column=1, sticky="nsew")
        
        nutrition_grid = tk.Frame(nutrition_frame, bg=COLORS["card"])
        nutrition_grid.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        nutrition_items = [
            ("Calories", self.recipe_nutrition_vars["calories"], COLORS["primary"]),
            ("Protein", self.recipe_nutrition_vars["protein"], COLORS["success"]),
            ("Fat", self.recipe_nutrition_vars["fat"], COLORS["warning"]),
            ("Carbs", self.recipe_nutrition_vars["carbs"], COLORS["accent"])
        ]
        
        # Create 2x2 grid for nutrition info display
        for i, (label, var, color) in enumerate(nutrition_items):
            row = i // 2
            col = i % 2
            
            item_frame = tk.Frame(nutrition_grid, bg=COLORS["card"])
            item_frame.grid(row=row, column=col, padx=15, pady=15, sticky="nsew")
            nutrition_grid.rowconfigure(row, weight=1)
            nutrition_grid.columnconfigure(col, weight=1)
            
            tk.Label(item_frame, text=label,
                    font=FONTS["heading"],
                    bg=COLORS["card"],
                    fg=color).pack(anchor=tk.CENTER, pady=(0, 5))
            
            tk.Label(item_frame, textvariable=var,
                    font=("Segoe UI", 12, "bold"),
                    bg=COLORS["card"],
                    fg=color).pack(anchor=tk.CENTER)
        
        # Remarks/Instructions section (below the top row)
        remarks_frame = tk.LabelFrame(right_panel,
                                     text="Remarks / Instructions",
                                     bg=COLORS["card"],
                                     fg=COLORS["text_light"],
                                     font=FONTS["body"])
        remarks_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(5, 10))
        
        self.remarks_text = tk.Text(remarks_frame,
                                   bg=COLORS["list_bg"],
                                   fg=COLORS["text_light"],
                                   font=FONTS["body"],
                                   height=4,
                                   wrap=tk.WORD,
                                   state=tk.DISABLED)
        
        scrollbar_remarks = tk.Scrollbar(remarks_frame)
        self.remarks_text.config(yscrollcommand=scrollbar_remarks.set)
        scrollbar_remarks.config(command=self.remarks_text.yview)
        
        self.remarks_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_remarks.pack(side=tk.RIGHT, fill=tk.Y)
    
    def calculate_nutrition(self, ingredients):
        # Calculate total nutrition information for a list of ingredients
        total_nutrition = {
            "calories": 0,
            "protein": 0,
            "fat": 0,
            "carbs": 0
        }
        
        for ingredient in ingredients:
            name = ingredient.get("name", "")
            quantity = ingredient.get("quantity", 0)
            unit = ingredient.get("unit", "g")
            
            if name in self.available_ingredients:
                nutrition_data = self.available_ingredients[name]
                
                # Calculate multiplier based on quantity and unit
                multiplier = self.calculate_multiplier(quantity, unit)
                
                # Add to total nutrition
                for key in total_nutrition:
                    total_nutrition[key] += nutrition_data[key] * multiplier
        
        # Round all values
        for key in total_nutrition:
            total_nutrition[key] = round(total_nutrition[key], 2)
        
        return total_nutrition
    
    def update_recipe_nutrition_display(self, nutrition):
        # Update the recipe nutrition display with calculated values
        self.recipe_nutrition_vars["calories"].set(f"{nutrition['calories']} kcal")
        self.recipe_nutrition_vars["protein"].set(f"{nutrition['protein']} g")
        self.recipe_nutrition_vars["fat"].set(f"{nutrition['fat']} g")
        self.recipe_nutrition_vars["carbs"].set(f"{nutrition['carbs']} g")
    
    def clear_recipe_nutrition_display(self):
        # Clear the recipe nutrition display to default values
        self.recipe_nutrition_vars["calories"].set("0 kcal")
        self.recipe_nutrition_vars["protein"].set("0 g")
        self.recipe_nutrition_vars["fat"].set("0 g")
        self.recipe_nutrition_vars["carbs"].set("0 g")
    
    def calculate_multiplier(self, quantity, unit):
        # Calculate multiplier for unit conversion to grams
        multiplier = quantity / 100.0  # Default for grams
        unit_lower = unit.lower()
        
        # Unit conversion factors for different measurement units
        if unit_lower == "ml":
            multiplier = quantity / 100.0  # ml is same as g for calculation
        elif unit_lower == "tbsp":
            multiplier = (quantity * 15) / 100.0
        elif unit_lower == "piece" or unit_lower == "slice":
            multiplier = quantity  # Piece/slice is counted directly
        # "g" unit is already handled by the default case
        
        return multiplier
    
    def load_recipes(self):
        # Load all recipes for current user from JSON file
        self.recipes = []
        self.filtered_recipes = []

        if not os.path.exists(self.recipes_file):
            return

        with open(self.recipes_file, 'r') as f:
            data = json.load(f)

        if self.current_user not in data:
            return

        # Reconstruct recipes list with proper structure
        for name, recipe in data[self.current_user].items():
            recipe_copy = recipe.copy()   # Avoid direct reference to original dict
            recipe_copy["name"] = name
            self.recipes.append({
                "name": name,
                "data": recipe_copy
            })

        self.filtered_recipes = self.recipes.copy()
        self.update_recipe_list()
    
    def update_recipe_list(self):
        # Update the recipe listbox with loaded recipes
        self.recipe_listbox.delete(0, tk.END)

        if not self.filtered_recipes:
            self.recipe_listbox.insert(tk.END, "No recipes found")
            return

        for r in self.filtered_recipes:
            self.recipe_listbox.insert(tk.END, r["name"])
    
    def filter_recipes(self, event=None):
        # Filter recipes based on search term and category
        search_term = self.search_var.get().lower()
        selected_category = self.category_filter_var.get()
        
        self.filtered_recipes = []

        for r in self.recipes:
            recipe_data = r["data"]
            recipe_name = r["name"].lower()
            recipe_category = recipe_data.get('meal_category', 'Other')
            
            # Check search term
            matches_search = search_term in recipe_name
            
            # Check category
            if selected_category == "All Categories":
                matches_category = True
            else:
                matches_category = recipe_category == selected_category
            
            if matches_search and matches_category:
                self.filtered_recipes.append(r)

        self.update_recipe_list()

    def on_recipe_select(self, event):
        # Handle recipe selection from listbox
        sel = self.recipe_listbox.curselection()
        if not sel:
            return

        index = sel[0]
        if index >= len(self.filtered_recipes):
            return

        recipe = self.filtered_recipes[index]["data"].copy()  # Create copy to avoid mutation
        self.display_recipe(recipe)

    def display_recipe(self, recipe_data):
        # Display recipe details in the UI
        # Update recipe name
        self.recipe_name_label.config(text=recipe_data.get('name', 'Unknown'))
        
        # Update meal category
        category = recipe_data.get('meal_category', 'Not specified')
        self.recipe_category_var.set(category)
        
        # Update date only (servings removed)
        self.date_label.config(text=recipe_data.get('created_date', 'Unknown'))
        
        # Update ingredients display
        self.ingredients_text.config(state=tk.NORMAL)
        self.ingredients_text.delete(1.0, tk.END)
        
        ingredients = recipe_data.get('ingredients', [])
        if ingredients:
            for ing in ingredients:
                name = ing.get('name', 'Unknown')
                quantity = ing.get('quantity', 0)
                unit = ing.get('unit', '')
                self.ingredients_text.insert(tk.END, f"• {name}: {quantity} {unit}\n")
        else:
            self.ingredients_text.insert(tk.END, "No ingredients listed.")
        
        self.ingredients_text.config(state=tk.DISABLED)
        
        # Calculate and display recipe nutrition information
        if ingredients and len(self.available_ingredients) > 0:
            nutrition = self.calculate_nutrition(ingredients)
            self.update_recipe_nutrition_display(nutrition)
        else:
            self.clear_recipe_nutrition_display()
        
        # Update remarks/instructions
        self.remarks_text.config(state=tk.NORMAL)
        self.remarks_text.delete(1.0, tk.END)
        
        remarks = recipe_data.get('remark', '')
        if remarks:
            self.remarks_text.insert(tk.END, remarks)
        else:
            self.remarks_text.insert(tk.END, "No remarks or instructions provided.")
        
        self.remarks_text.config(state=tk.DISABLED)
    
    def clear_recipe_display(self):
        # Clear all recipe details from display
        self.recipe_name_label.config(text="Select a recipe")
        self.recipe_category_var.set("")
        self.date_label.config(text="")
        
        # Clear ingredients
        self.ingredients_text.config(state=tk.NORMAL)
        self.ingredients_text.delete(1.0, tk.END)
        self.ingredients_text.config(state=tk.DISABLED)
        
        # Clear nutrition display
        self.clear_recipe_nutrition_display()
        
        # Clear remarks
        self.remarks_text.config(state=tk.NORMAL)
        self.remarks_text.delete(1.0, tk.END)
        self.remarks_text.config(state=tk.DISABLED)
    
    def go_back(self):
        # Return to main menu using callback function
        if self.back_to_main_callback:
            self.back_to_main_callback()