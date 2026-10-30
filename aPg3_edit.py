import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import datetime
from datetime import date, timedelta
from typing import List, Dict, Any
from globalData import *

"""
Recipe organizer and meal planner:
Create/edit recipes, calculate nutrition, plan weekly meals, and track cooking history
"""

# Define color scheme 
COLORS = {
    "primary": "#ffb3b3", "secondary": "#ff6666", "accent": "#ff9999",
    "success": "#73AB84", "danger": "#ff4d4d", "warning": "#ffcc66",
    "light": "#f0f0f0", "dark": "#000000", "bg": "#262626",
    "card": "#1a1a1a", "editor_bg": "#262626", "list_bg": "#333333",
    "button_bg": "#ffb3b3", "input_bg": "#333333", "text_light": "#ffffff",
    "text_dark": "#000000"
}

# Define font styles 
FONTS = {
    "title": ("Comic Sans MS", 24, "bold"),"subtitle": ("Segoe UI", 18, "bold"),
    "heading": ("Segoe UI", 14, "bold"),"body": ("Segoe UI", 11),
    "small": ("Segoe UI", 10),"button": ("Segoe UI", 11, "bold")
}

class MealLog:
    """Represents a logged meal with date, 
    recipe and meal type"""
    
    def __init__(self, date=None, recipe_name="", meal_type="", meal_category=""):
        # Initialize meal log with current date if not provided
        self.date = date if date else datetime.date.today().isoformat()
        self.recipe_name = recipe_name
        self.meal_type = meal_type
        self.meal_category = meal_category
    
    def to_dict(self) -> Dict[str, Any]:
        #Convert meal log to dictionary for JSON storage
        return {
            "date": self.date,
            "recipe_name": self.recipe_name,
            "meal_type": self.meal_type,
            "meal_category": self.meal_category
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'MealLog':
        #Create meal log object from dictionary data
        return cls(
            date=data.get("date", datetime.date.today().isoformat()),
            recipe_name=data.get("recipe_name", ""),
            meal_type=data.get("meal_type", ""),
            meal_category=data.get("meal_category", "")
        )

class Ingredient:
    """Represents a food ingredient with 
    nutritional information"""
    
    def __init__(self, name: str, category: str, quantity: float, unit: str,
                 calories: float, protein: float, fat: float, carbs: float):
        self.name = name
        self.category = category
        self.quantity = quantity
        self.unit = unit
        self.calories = calories
        self.protein = protein
        self.fat = fat
        self.carbs = carbs
    
    def to_dict(self) -> Dict[str, Any]:
        #Convert ingredient to dictionary for JSON storage
        return {"name": self.name, "category": self.category, "quantity": self.quantity,
                "unit": self.unit, "calories": self.calories, "protein": self.protein,
                "fat": self.fat, "carbs": self.carbs}
    
    @classmethod #makes the method callable on the class itself without needing an instance
    def from_dict(cls, data: Dict[str, Any]) -> 'Ingredient':
        #Create ingredient object from dictionary data
        return cls(name=data.get("name", ""), category=data.get("category", ""),
                   quantity=data.get("quantity", 0.0), unit=data.get("unit", ""),
                   calories=data.get("calories", 0.0), protein=data.get("protein", 0.0),
                   fat=data.get("fat", 0.0), carbs=data.get("carbs", 0.0))
    
    def calculate_nutrition(self) -> Dict[str, float]:
        #Calculate nutritional values based on quantity and unit
        multiplier = self.quantity / 100.0
        unit_lower = self.unit.lower()

        # Convert different units to standard grams for calculation
        match unit_lower:
            case "ml": 
                multiplier = self.quantity / 100.0
            case "tbsp": 
                multiplier *= 15
            case "piece" | "slice": 
                multiplier = self.quantity  # Direct count for pieces/slices
            case _:  # "g" and any other units default to grams
                multiplier = self.quantity / 100.0

        # Return calculated nutritional values
        return {"calories": round(self.calories * multiplier, 2),
                "protein": round(self.protein * multiplier, 2),
                "fat": round(self.fat * multiplier, 2),
                "carbs": round(self.carbs * multiplier, 2)}

class Recipe:
    """Represents a recipe with ingredients and nutritional info"""
    
    def __init__(self, name: str, created_date: str = None,
                 ingredients: List[Ingredient] = None, remark: str = "",
                 meal_category: str = "Other"):
        self.name = name
        self.created_date = created_date if created_date else datetime.date.today().isoformat()
        self.ingredients = ingredients if ingredients else []
        self.remark = remark
        self.meal_category = meal_category
    
    def to_dict(self) -> Dict[str, Any]:
        #Convert recipe to dictionary for JSON storage
        return {"name": self.name, "created_date": self.created_date,
                "ingredients": [ing.to_dict() for ing in self.ingredients],
                "remark": self.remark,
                "meal_category": self.meal_category}
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Recipe':
        #Create recipe object from dictionary data
        ingredients = []
        if "ingredients" in data:
            ingredients = [Ingredient.from_dict(ing_data) for ing_data in data["ingredients"]]

        return cls(name=data.get("name", ""),
                   created_date=data.get("created_date", datetime.date.today().isoformat()),
                   ingredients=ingredients, 
                   remark=data.get("remark", ""),
                   meal_category=data.get("meal_category", "Other"))
    
    def calculate_total_nutrition(self) -> Dict[str, float]:
        #Calculate total nutrition for all ingredients in recipe
        total_nutrition = {"calories": 0.0, "protein": 0.0, "fat": 0.0, "carbs": 0.0}

        # Sum nutrition from all ingredients
        for ingredient in self.ingredients:
            nutrition = ingredient.calculate_nutrition()
            for key in total_nutrition:
                total_nutrition[key] += nutrition[key]
        
        # Round all values
        for key in total_nutrition:
            total_nutrition[key] = round(total_nutrition[key], 2)
        
        return total_nutrition

class editMenu(tk.Frame):
    """Main application window for recipe and meal management"""
    
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        
        # Set up styling and configuration
        self.configure_styles()
        self.configure(bg=COLORS["bg"])
        
        # Initialize data storage
        self.meal_logs = []
        self.recipes = []
        self.available_ingredients = []
        self.meal_types = ["Breakfast", "Lunch", "Dinner"]
        
        # File names for data persistence
        self.meal_logs_file = "meal_logs.json"
        self.recipes_file = "recipes.json"
        self.ingredients_file = "PartA_ingredient.json"
        
        self.current_user = None
        
        # Set current week start date (Monday)
        today = datetime.date.today()
        self.current_week_start = today - timedelta(days=today.weekday())
        
        # Initialize GUI
        self.setup_variables()
        self.load_data()
        self.setup_main_menu()

        # Callback functions for navigation
        self.back_to_main_menu_callback = None
        self.back_to_selection_callback = None
        self.readonly_mode = False

    def set_current_user(self, username):
        #Set the current user and load their data
        self.current_user = username
        self.load_data()

    def configure_styles(self):
        #Configure ttk styles for the application
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure various style elements (frames, buttons, labels, etc.)
        style.configure('Main.TFrame', background=COLORS["bg"])
        style.configure('Card.TLabelframe', background=COLORS["card"], foreground=COLORS["text_light"],
                       bordercolor=COLORS["primary"], relief="solid", borderwidth=2)
        style.configure('Card.TLabelframe.Label', font=FONTS["heading"], background=COLORS["card"],
                       foreground=COLORS["primary"])
        style.configure('Primary.TButton', font=FONTS["button"], background=COLORS["primary"],
                       foreground=COLORS["text_dark"], borderwidth=0, focuscolor='none', focusthickness=0, padding=7)
        style.map('Primary.TButton', background=[('active', COLORS["accent"]), ('pressed', COLORS["secondary"])],
                 foreground=[('active', COLORS["text_dark"]), ('pressed', COLORS["text_dark"])])
        style.configure('Secondary.TButton', font=FONTS["button"], background=COLORS["secondary"],
                       foreground=COLORS["text_dark"], borderwidth=0, padding=7)
        style.map('Secondary.TButton', background=[('active', '#ff3333'), ('pressed', '#cc0000')],
                 foreground=[('active', COLORS["text_dark"]), ('pressed', COLORS["text_dark"])])
        style.configure('Danger.TButton', font=FONTS["button"], background=COLORS["danger"],
                       foreground=COLORS["text_dark"], borderwidth=0, padding=7)
        style.map('Danger.TButton', background=[('active', '#ff1a1a'), ('pressed', '#b30000')],
                 foreground=[('active', COLORS["text_dark"]), ('pressed', COLORS["text_dark"])])
        style.configure('Custom.TCombobox', font=FONTS["body"], fieldbackground=COLORS["input_bg"],
                        background=COLORS["input_bg"], foreground=COLORS["text_dark"],
                        arrowcolor=COLORS["text_light"], arrowbackground=COLORS["text_light"])
        style.configure('Custom.TTreeview', font=FONTS["small"], background=COLORS["list_bg"],
                       fieldbackground=COLORS["list_bg"], foreground=COLORS["text_light"], rowheight=25)
        style.configure('Custom.TTreeview.Heading', font=FONTS["heading"], background=COLORS["primary"],
                       foreground=COLORS["text_dark"], relief="flat")
        style.map('Custom.TTreeview.Heading', background=[('active', COLORS["accent"])])
        style.configure('Title.TLabel', font=FONTS["title"], background=COLORS["bg"], foreground=COLORS["primary"])
        style.configure('Subtitle.TLabel', font=FONTS["subtitle"], background=COLORS["bg"], foreground=COLORS["text_light"])
        style.configure('Heading.TLabel', font=FONTS["heading"], background=COLORS["card"], foreground=COLORS["text_light"])
        style.configure('Body.TLabel', font=FONTS["body"], background=COLORS["card"], foreground=COLORS["text_light"])
        style.configure('Warning.TButton', font=FONTS["button"], background=COLORS["warning"],
                    foreground=COLORS["text_dark"], borderwidth=0, padding=7)
        style.map('Warning.TButton', background=[('active', '#ffcc00'), ('pressed', '#e6b800')],
                foreground=[('active', COLORS["text_dark"]), ('pressed', COLORS["text_dark"])])
    
    def setup_variables(self):
        #Initialize tkinter StringVars and other variables
        self.recipe_name_var = tk.StringVar()
        self.recipe_category_var = tk.StringVar(value="Other")  # Default value
        self.recipe_ing_category_var = tk.StringVar()
        self.recipe_ingredient_var = tk.StringVar()
        self.recipe_quantity_var = tk.DoubleVar(value=100.0)
        self.recipe_unit_var = tk.StringVar(value="g")
        self.recipe_nutrition_vars = {
            "calories": tk.StringVar(value="0 kcal"),
            "protein": tk.StringVar(value="0 g"),
            "fat": tk.StringVar(value="0 g"),
            "carbs": tk.StringVar(value="0 g")
        }
        self.recipe_search_var = tk.StringVar()
        self.recipe_category_filter_var = tk.StringVar(value="All Categories")
        
        self.filtered_recipes = []  # Store filtered recipes
        
    def load_data(self):
        #Load meal logs, recipes, and ingredients for current user
        try:
            # Load meal logs from JSON file - LINKED TO USER
            self.meal_logs = []
            if os.path.exists(self.meal_logs_file):
                with open(self.meal_logs_file, 'r', encoding='utf-8') as f:
                    all_meal_logs_data = json.load(f)
                
                # Load only meal logs for current user
                if self.current_user and isinstance(all_meal_logs_data, dict):
                    if self.current_user in all_meal_logs_data:
                        user_meal_logs = all_meal_logs_data[self.current_user]
                        if isinstance(user_meal_logs, list):
                            self.meal_logs = [MealLog.from_dict(data) for data in user_meal_logs]
                        else:
                            print(f"Warning: meal_logs data for {self.current_user} is not a list")
                    else:
                        print(f"No meal logs found for user: {self.current_user}")
            
            # Load recipes
            self.recipes = []
            self.filtered_recipes = []  # Initialize filtered_recipes
            if os.path.exists(self.recipes_file):
                with open(self.recipes_file, 'r', encoding='utf-8') as f:
                    all_recipes_data = json.load(f)
                
                # Load only recipes for current user
                if self.current_user and isinstance(all_recipes_data, dict):
                    if self.current_user in all_recipes_data:
                        user_recipes = all_recipes_data[self.current_user]
                        
                        if isinstance(user_recipes, dict):
                            for recipe_name, recipe_data in user_recipes.items():
                                if isinstance(recipe_data, dict):
                                    # Ensure the recipe_data has the 'name' field
                                    if 'name' not in recipe_data:
                                        recipe_data['name'] = recipe_name
                                    
                                    # Convert dict to Recipe object
                                    try:
                                        recipe = Recipe.from_dict(recipe_data)
                                        self.recipes.append(recipe)
                                    except Exception as e:
                                        print(f"Error loading recipe {recipe_name}: {e}")
                        else:
                            print(f"Warning: recipes for {self.current_user} is not a dict")
                    else:
                        print(f"No recipes found for user: {self.current_user}")
                        self.recipes = []  # Ensure empty list
            
            # Initialize filtered_recipes with all recipes
            self.filtered_recipes = self.recipes.copy()
            
            # Load available ingredients from JSON file
            self.load_available_ingredients()
            
            # Refresh display if GUI is already created
            if hasattr(self, 'recipe_listbox'):
                self.display_recipes()
                
        except Exception as e:
            print(f"Error in load_data: {e}")
            # Initialize empty lists on error
            self.recipes = []
            self.filtered_recipes = []
            self.meal_logs = []

    def load_available_ingredients(self):
        #Load available ingredients from JSON database
        try:
            if os.path.exists(self.ingredients_file):
                with open(self.ingredients_file, 'r', encoding='utf-8') as f:
                    ingredients_data = json.load(f)
                    
                self.available_ingredients = []
                for category, items in ingredients_data.items():
                    for item in items:
                        if isinstance(item, dict):
                            ingredient = Ingredient(
                                name=item.get("name", ""),
                                category=category,
                                quantity=item.get("quantity", 100.0),
                                unit=item.get("unit", "g"),
                                calories=item.get("calories", 0.0),
                                protein=item.get("protein", 0.0),
                                fat=item.get("fat", 0.0),
                                carbs=item.get("carbs", 0.0)
                            )
                            self.available_ingredients.append(ingredient)
        except Exception as e:
            print(f"Error loading ingredients: {e}")
    
    def save_data(self):
        #Save meal logs to JSON file
        try:
            # Load existing data or create new
            if os.path.exists(self.meal_logs_file):
                with open(self.meal_logs_file, 'r', encoding='utf-8') as f:
                    try:
                        all_data = json.load(f)
                    except json.JSONDecodeError:
                        all_data = {}
            else:
                all_data = {}
            
            if not isinstance(all_data, dict):
                all_data = {}
            
            # Ensure current user has a section
            if self.current_user not in all_data:
                all_data[self.current_user] = []
            
            # Save meal logs for current user
            all_data[self.current_user] = [log.to_dict() for log in self.meal_logs]
            
            with open(self.meal_logs_file, 'w', encoding='utf-8') as f:
                json.dump(all_data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save meal logs: {str(e)}")
    
    def save_recipes(self):
        #Save recipes to JSON file for current user
        try:
            # Load existing data or create new
            if os.path.exists(self.recipes_file):
                with open(self.recipes_file, 'r', encoding='utf-8') as f:
                    try:
                        all_data = json.load(f)
                    except json.JSONDecodeError:
                        all_data = {}
            else:
                all_data = {}
            
            if not isinstance(all_data, dict):
                all_data = {}
            
            # Ensure current user has a section
            if self.current_user not in all_data:
                all_data[self.current_user] = {}
            
            # Convert recipes to dictionary format
            user_recipes = {}
            for recipe in self.recipes:
                if isinstance(recipe, Recipe):
                    user_recipes[recipe.name] = recipe.to_dict()
                elif isinstance(recipe, dict):
                    if 'name' in recipe:
                        user_recipes[recipe['name']] = recipe
            
            # Save to file
            all_data[self.current_user] = user_recipes
            
            with open(self.recipes_file, 'w', encoding='utf-8') as f:
                json.dump(all_data, f, ensure_ascii=False, indent=2)
            
            return True
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save recipes: {str(e)}")
            return False
        
    def set_back_callbacks(self, back_to_main, back_to_selection):
        #Set callback functions for navigation buttons
        self.back_to_main_menu_callback = back_to_main
        self.back_to_selection_callback = back_to_selection
    
    def go_back_to_main_menu(self):
        #Navigate back to main menu
        if self.back_to_main_menu_callback:
            self.back_to_main_menu_callback()
    
    def go_back_to_selection(self):
        #Navigate back to selection screen
        if self.back_to_selection_callback:
            self.back_to_selection_callback()
    
    def setup_main_menu(self):
        #Create the main menu interface with two cards
        for widget in self.winfo_children():
            widget.destroy()
        
        # Create main container
        main_container = ttk.Frame(self, style='Main.TFrame')
        main_container.pack(fill=tk.BOTH, expand=True, padx=30, pady=30)
        
        # Title section
        title_frame = ttk.Frame(main_container, style='Main.TFrame')
        title_frame.pack(fill=tk.X, pady=(0, 40))
        
        title_label = tk.Label(title_frame, text='Ψ(￣∀￣)Ψ',
                            font=FONTS["title"], bg=COLORS["bg"], fg=COLORS["primary"])
        title_label.pack()
        
        subtitle_label = tk.Label(title_frame, text='~Organize your recipes better than your social life~',
                                font=FONTS["heading"], bg=COLORS["bg"], fg=COLORS["text_light"])
        subtitle_label.pack(pady=(20, 0))

        # Cards section for two main features
        cards_frame = ttk.Frame(main_container, style='Main.TFrame')
        cards_frame.pack(fill=tk.BOTH, expand=True)
        
        # Recipe Organizer card
        recipe_card = ttk.LabelFrame(cards_frame, style='Card.TLabelframe', padding=50)
        recipe_card.grid(row=0, column=0, padx=20, pady=0, sticky="nsew")
        
        # Make card clickable
        recipe_card.bind("<Button-1>", lambda e: self.open_recipe_organizer())
        recipe_card.bind("<Enter>", lambda e: recipe_card.config(cursor="hand2"))
        recipe_card.bind("<Leave>", lambda e: recipe_card.config(cursor=""))
        
        tk.Label(recipe_card, text="📋", font=FONTS["title"], bg=COLORS["card"],
                fg=COLORS["primary"]).pack(pady=(0, 20))
        
        tk.Label(recipe_card, text="Recipe Organizer", font=FONTS["subtitle"],
                bg=COLORS["card"], fg=COLORS["text_light"]).pack(pady=(0, 20))
        
        # Meals Recorder card
        meal_card = ttk.LabelFrame(cards_frame, style='Card.TLabelframe', padding=50)
        meal_card.grid(row=0, column=1, padx=20, pady=0, sticky="nsew")
        
        meal_card.bind("<Button-1>", lambda e: self.open_weekly_recorder())
        meal_card.bind("<Enter>", lambda e: meal_card.config(cursor="hand2"))
        meal_card.bind("<Leave>", lambda e: meal_card.config(cursor=""))
        
        tk.Label(meal_card, text="📅", font=FONTS["title"], bg=COLORS["card"],
                fg=COLORS["primary"]).pack(pady=(0, 20))
        
        tk.Label(meal_card, text="Meals Recorder", font=FONTS["subtitle"],
                bg=COLORS["card"], fg=COLORS["text_light"]).pack(pady=(0, 20))
        
        cards_frame.columnconfigure(0, weight=1)
        cards_frame.columnconfigure(1, weight=1)
        
        # Back button
        back_frame = ttk.Frame(main_container, style='Main.TFrame')
        back_frame.pack(fill=tk.X, pady=(40, 0))
        
        StyledButton(back_frame, text="← Back",
                    command=self.go_back_to_main_menu,
                    style_name='primary', width=20).pack()
    
    def open_recipe_organizer(self):
        #Open the recipe organizer interface
        self.setup_recipe_organizer_gui()
    
    def setup_recipe_organizer_gui(self):
        #Create the recipe organizer interface
        for widget in self.winfo_children():
            widget.destroy()
        
        main_container = ttk.Frame(self, style='Main.TFrame')
        main_container.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Title section with back button
        title_frame = ttk.Frame(main_container, style='Main.TFrame')
        title_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(title_frame, text="🍳 Recipe Organizer",
                font=FONTS["title"],
                bg=COLORS["bg"],
                fg=COLORS["primary"]).pack(side=tk.LEFT, anchor="w")
        
        StyledButton(title_frame, text="← Back",
                    command=self.go_back_to_selection,
                    style_name='primary').pack(side=tk.RIGHT)
        
        # Main content area split into left and right panels
        content_frame = ttk.Frame(main_container, style='Main.TFrame')
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Left panel: Recipe list
        left_frame = ttk.LabelFrame(content_frame, text="Recipes",
                                   style='Card.TLabelframe', padding=10)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        # Search and filter bar for recipes
        filter_frame = ttk.Frame(left_frame, style='Main.TFrame')
        filter_frame.pack(fill=tk.X, pady=(0, 8))
        
        # Search entry
        tk.Label(filter_frame, text="🔍 Search:",
                 font=FONTS["body"],
                 bg=COLORS["card"],
                 fg=COLORS["text_light"]).pack(side=tk.LEFT, padx=(0, 5))
        
        search_entry = ttk.Entry(filter_frame, textvariable=self.recipe_search_var,
                                width=13, font=FONTS["small"])
        search_entry.pack(side=tk.LEFT, padx=(0, 10))
        search_entry.bind("<KeyRelease>", lambda e: self.filter_recipes())
        
        # Category filter
        tk.Label(filter_frame, text="Category:",
                 font=FONTS["body"],
                 bg=COLORS["card"],
                 fg=COLORS["text_light"]).pack(side=tk.LEFT, padx=(0, 5))
        
        category_filter_combo = ttk.Combobox(filter_frame,
                                           textvariable=self.recipe_category_filter_var,
                                           values=["All Categories"] + RECIPE_CATEGORIES,
                                           state="readonly",
                                           width=10,
                                           font=FONTS["small"])
        category_filter_combo.pack(side=tk.LEFT)
        category_filter_combo.bind("<<ComboboxSelected>>", lambda e: self.filter_recipes())
        
        # Recipe listbox with scrollbar
        listbox_frame = ttk.Frame(left_frame, style='Main.TFrame')
        listbox_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 8))
        
        self.recipe_listbox = tk.Listbox(listbox_frame, font=FONTS["small"],
                                        bg=COLORS["list_bg"], fg=COLORS["text_light"],
                                        selectbackground=COLORS["primary"],
                                        selectmode=tk.SINGLE, height=10, width=12)
        scrollbar = ttk.Scrollbar(listbox_frame, orient=tk.VERTICAL,
                                 command=self.recipe_listbox.yview)
        self.recipe_listbox.configure(yscrollcommand=scrollbar.set)
        
        self.recipe_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.recipe_listbox.bind('<<ListboxSelect>>', self.on_recipe_select)
        
        # Buttons for recipe actions
        list_action_frame = ttk.Frame(left_frame, style='Main.TFrame')
        list_action_frame.pack(fill=tk.X, pady=(0, 5))
        
        StyledButton(list_action_frame, text="➕ New Recipe",
                    command=self.new_recipe,
                    style_name='primary').pack(side=tk.LEFT)
        
        StyledButton(list_action_frame, text="🗑️Delete",
                    command=self.delete_recipe,
                    style_name='danger').pack(side=tk.RIGHT)
        
        # Right panel: Recipe editor
        right_frame = ttk.LabelFrame(content_frame, text="Recipe Editor",
                                    style='Card.TLabelframe', padding=10)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Notebook for tabs (Details and Ingredients)
        self.editor_notebook = ttk.Notebook(right_frame)
        self.editor_notebook.pack(fill=tk.BOTH, expand=True)
        
        # Details tab
        details_tab = ttk.Frame(self.editor_notebook, style='Main.TFrame')
        self.editor_notebook.add(details_tab, text="📝 Details")
        
        # Basic recipe information
        basic_frame = ttk.LabelFrame(details_tab, text="Basic Information",
                                    style='Card.TLabelframe', padding=10)
        basic_frame.pack(fill=tk.X, pady=(0, 8), padx=5)
        
        # Recipe name field
        name_frame = ttk.Frame(basic_frame, style='Main.TFrame')
        name_frame.pack(fill=tk.X, pady=(0, 8))
        
        tk.Label(name_frame, text="Recipe Name:",
                 font=FONTS["body"],
                 bg=COLORS["card"],
                 fg=COLORS["text_light"]).pack(side=tk.LEFT, padx=(0, 15))
        
        name_entry = ttk.Entry(name_frame, textvariable=self.recipe_name_var,
                 font=FONTS["body"])
        name_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # Meal category field - REQUIRED FIELD
        category_frame = ttk.Frame(basic_frame, style='Main.TFrame')
        category_frame.pack(fill=tk.X, pady=(8, 0))
        
        tk.Label(category_frame, text="Meal Category:",
                 font=FONTS["body"],
                 bg=COLORS["card"],
                 fg=COLORS["text_light"]).pack(side=tk.LEFT, padx=(0, 15))
        
        category_combo = ttk.Combobox(category_frame, textvariable=self.recipe_category_var,
                                     values=RECIPE_CATEGORIES,
                                     state="readonly",
                                     font=FONTS["body"],
                                     width=20)
        category_combo.pack(side=tk.LEFT)
        
        # Remarks/Instructions field
        remarks_frame = ttk.LabelFrame(details_tab, text="Remarks / Instructions",
                                      style='Card.TLabelframe', padding=10)
        remarks_frame.pack(fill=tk.BOTH, expand=True, padx=5)
        
        self.recipe_remarks_text = tk.Text(remarks_frame, font=FONTS["body"],
                                   bg=COLORS["editor_bg"], fg=COLORS["text_light"],
                                   wrap=tk.WORD, height=6)
        scrollbar_remarks = ttk.Scrollbar(remarks_frame, command=self.recipe_remarks_text.yview)
        self.recipe_remarks_text.configure(yscrollcommand=scrollbar_remarks.set)
        
        self.recipe_remarks_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_remarks.pack(side=tk.RIGHT, fill=tk.Y)

        # Ingredients tab
        ingredients_tab = ttk.Frame(self.editor_notebook, style='Main.TFrame')
        self.editor_notebook.add(ingredients_tab, text="🥕 Ingredients")

        main_ing_frame = ttk.Frame(ingredients_tab, style='Main.TFrame')
        main_ing_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=3)

        # Top section: Add new ingredient
        top_frame = ttk.LabelFrame(main_ing_frame, text="Add Ingredient",
                                style='Card.TLabelframe', padding=10)
        top_frame.pack(fill=tk.X, pady=(0, 8))

        # Ingredient category selection
        category_row = ttk.Frame(top_frame, style='Main.TFrame')
        category_row.pack(fill=tk.X, pady=(0, 8))

        tk.Label(category_row, text="Category:",
                font=FONTS["body"],
                bg=COLORS["card"],
                fg=COLORS["text_light"]).pack(side=tk.LEFT, padx=(0, 10))

        self.recipe_ing_category_combo = ttk.Combobox(category_row, textvariable=self.recipe_ing_category_var,
                                            state="readonly", font=FONTS["body"], width=15)
        self.recipe_ing_category_combo.pack(side=tk.LEFT, padx=(0, 20))
        self.recipe_ing_category_combo.bind('<<ComboboxSelected>>', self.update_ingredient_list)

        # Ingredient selection
        tk.Label(category_row, text="Ingredient:",
                font=FONTS["body"],
                bg=COLORS["card"],
                fg=COLORS["text_light"]).pack(side=tk.LEFT, padx=(0, 10))

        self.recipe_ingredient_combo = ttk.Combobox(category_row, textvariable=self.recipe_ingredient_var,
                                            state="readonly", font=FONTS["body"], width=20)
        self.recipe_ingredient_combo.pack(side=tk.LEFT, fill=tk.X, expand=True)

        # Quantity and unit selection
        quantity_row = ttk.Frame(top_frame, style='Main.TFrame')
        quantity_row.pack(fill=tk.X, pady=(0, 10))

        tk.Label(quantity_row, text="Quantity:",
                font=FONTS["body"],
                bg=COLORS["card"],
                fg=COLORS["text_light"]).pack(side=tk.LEFT, padx=(0, 10))

        quantity_spinbox = ttk.Spinbox(quantity_row, from_=0.1, to=1000, increment=0.1,
                textvariable=self.recipe_quantity_var, font=FONTS["body"], width=10)
        quantity_spinbox.pack(side=tk.LEFT, padx=(0, 20))

        tk.Label(quantity_row, text="Unit:",
                font=FONTS["body"],
                bg=COLORS["card"],
                fg=COLORS["text_light"]).pack(side=tk.LEFT, padx=(0, 10))

        unit_combo = ttk.Combobox(quantity_row, textvariable=self.recipe_unit_var,
                                values=["g", "ml", "tbsp", "piece", "slice"],
                                state="readonly", font=FONTS["body"], width=10)
        unit_combo.pack(side=tk.LEFT, padx=(0, 20))

        StyledButton(quantity_row, text="➕ Add",
                    command=self.add_ingredient_to_recipe,
                    style_name='primary').pack(side=tk.LEFT)

        # Bottom section: Current ingredients and nutrition info
        bottom_frame = ttk.Frame(main_ing_frame, style='Main.TFrame')
        bottom_frame.pack(fill=tk.BOTH, expand=True, pady=(5, 0))

        # Left: Current ingredients list
        left_bottom_frame = ttk.LabelFrame(bottom_frame, text="Current Ingredients",
                                        style='Card.TLabelframe', padding=10)
        left_bottom_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 8))

        listbox_container = ttk.Frame(left_bottom_frame, style='Main.TFrame')
        listbox_container.pack(fill=tk.BOTH, expand=True, pady=(0, 8))

        self.recipe_current_ingredients_listbox = tk.Listbox(listbox_container,
                                                        font=FONTS["body"],
                                                        bg=COLORS["list_bg"],
                                                        fg=COLORS["text_light"],
                                                        height=3)
        scrollbar_ing = ttk.Scrollbar(listbox_container,
                                orient=tk.VERTICAL,
                                command=self.recipe_current_ingredients_listbox.yview)
        self.recipe_current_ingredients_listbox.configure(yscrollcommand=scrollbar_ing.set)

        self.recipe_current_ingredients_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_ing.pack(side=tk.RIGHT, fill=tk.Y)

        # Buttons for ingredient management
        ing_action_frame = ttk.Frame(left_bottom_frame, style='Main.TFrame')
        ing_action_frame.pack(fill=tk.X, pady=(5, 0))

        button_container = ttk.Frame(ing_action_frame, style='Main.TFrame')
        button_container.pack(fill=tk.X)

        StyledButton(button_container, text="➖ Remove",
                    command=self.remove_ingredient,
                    style_name='primary', width=15).pack(side=tk.LEFT, padx=(0, 10), fill=tk.X, expand=True)

        StyledButton(button_container, text="🗑️Clear List",
                    command=lambda: self.recipe_current_ingredients_listbox.delete(0, tk.END),
                    style_name='secondary', width=15).pack(side=tk.RIGHT, fill=tk.X, expand=True)

        # Right: Nutrition information display
        right_bottom_frame = ttk.LabelFrame(bottom_frame, text="Nutrition Information",
                                        style='Card.TLabelframe', padding=10)
        right_bottom_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        nutrition_grid = ttk.Frame(right_bottom_frame, style='Main.TFrame')
        nutrition_grid.pack(fill=tk.BOTH, expand=True, pady=(5, 5))

        # Display four nutrition values in a grid
        nutrition_items = [
            ("Calories", self.recipe_nutrition_vars["calories"], COLORS["primary"]),
            ("Protein", self.recipe_nutrition_vars["protein"], COLORS["success"]),
            ("Fat", self.recipe_nutrition_vars["fat"], COLORS["warning"]),
            ("Carbs", self.recipe_nutrition_vars["carbs"], COLORS["accent"])
        ]

        for i, (label, var, color) in enumerate(nutrition_items):
            row = i // 2
            col = i % 2
            
            item_frame = ttk.Frame(nutrition_grid, style='Main.TFrame')
            item_frame.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")
            nutrition_grid.rowconfigure(row, weight=1)
            nutrition_grid.columnconfigure(col, weight=1)
            
            tk.Label(item_frame, text=label,
                    font=FONTS["body"],
                    bg=COLORS["card"],
                    fg=color).pack(anchor=tk.W, pady=(3, 0))
            
            tk.Label(item_frame, textvariable=var,
                    font=FONTS["heading"],
                    bg=COLORS["card"],
                    fg=color).pack(anchor=tk.W, pady=(3, 0))
        
        # Bottom buttons for recipe actions
        bottom_buttons_frame = ttk.Frame(right_frame, style='Main.TFrame')
        bottom_buttons_frame.pack(fill=tk.X, pady=(10, 0))
        
        buttons_container = ttk.Frame(bottom_buttons_frame, style='Main.TFrame')
        buttons_container.pack(fill=tk.X)

        clear_button = StyledButton(buttons_container, text="🗑️Clear All",
                                command=self.clear_recipe_form,
                                style_name='danger',
                                width=15)
        clear_button.pack(side=tk.LEFT, padx=(0, 20))

        save_button = StyledButton(buttons_container, text="💾 Save Recipe",
                                command=self.save_current_recipe,
                                style_name='warning',
                                width=15)
        save_button.pack(side=tk.RIGHT)

        # Initialize GUI elements
        self.update_ingredient_categories()
        self.display_recipes()
        self.clear_recipe_form()
    
    def display_recipes(self):
        #Display all recipes in the listbox
        if not hasattr(self, 'recipe_listbox'):
            return
        
        self.recipe_listbox.delete(0, tk.END)
        self.filtered_recipes = []  # Reset filtered list
        
        # Add each recipe to the listbox and filtered list
        for recipe in self.recipes:
            if isinstance(recipe, Recipe):
                display_text = f"{recipe.name}"
                self.recipe_listbox.insert(tk.END, display_text)
                self.filtered_recipes.append(recipe)  # Add to filtered list
            elif isinstance(recipe, dict):
                name = recipe.get('name', 'Unknown Recipe')
                self.recipe_listbox.insert(tk.END, f"{name}")
                self.filtered_recipes.append(recipe)  # Add to filtered list
                            
    def filter_recipes(self):
        #Filter recipes based on search term and category
        if not hasattr(self, 'recipe_listbox'):
            return
        
        search_term = self.recipe_search_var.get().lower()
        selected_category = self.recipe_category_filter_var.get()
        
        self.recipe_listbox.delete(0, tk.END)
        self.filtered_recipes = []  # Clear filtered list
        
        # Show only recipes matching search term and category
        for recipe in self.recipes:
            if isinstance(recipe, Recipe):
                recipe_name = recipe.name.lower()
                recipe_category = recipe.meal_category
                
                # Check search term
                matches_search = search_term in recipe_name
                
                # Check category
                if selected_category == "All Categories":
                    matches_category = True
                else:
                    matches_category = recipe_category == selected_category
                
                if matches_search and matches_category:
                    self.filtered_recipes.append(recipe)  # Add to filtered list
                    self.recipe_listbox.insert(tk.END, f"{recipe.name}")
            elif isinstance(recipe, dict):
                name = recipe.get('name', '').lower()
                category = recipe.get('meal_category', 'Other')
                
                matches_search = search_term in name
                matches_category = (selected_category == "All Categories" or 
                                   category == selected_category)
                
                if matches_search and matches_category:
                    self.filtered_recipes.append(recipe)  # Add to filtered list
                    self.recipe_listbox.insert(tk.END, f"{recipe.get('name', 'Unknown')}")

    def on_recipe_select(self, event):
        #Handle recipe selection from listbox
        if not hasattr(self, 'recipe_listbox'):
            return
        
        selection = self.recipe_listbox.curselection()
        if not selection:
            return
        
        index = selection[0]
        # Use filtered_recipes list instead of self.recipes
        if 0 <= index < len(self.filtered_recipes):
            recipe = self.filtered_recipes[index]  # Get from filtered list
            
            # Convert dict to Recipe object if needed
            if isinstance(recipe, dict):
                self.current_recipe = Recipe.from_dict(recipe)
            else:
                self.current_recipe = recipe
            
            self.load_recipe_details()

    def load_recipe_details(self):
        #Load selected recipe details into editor fields
        if not hasattr(self, 'current_recipe') or self.current_recipe is None:
            return
        
        # Set recipe name
        if hasattr(self, 'recipe_name_var'):
            self.recipe_name_var.set(self.current_recipe.name)
        
        # Set meal category
        if hasattr(self, 'recipe_category_var'):
            self.recipe_category_var.set(self.current_recipe.meal_category)
        
        # Set ingredients list
        if hasattr(self, 'recipe_current_ingredients_listbox'):
            self.recipe_current_ingredients_listbox.delete(0, tk.END)
            for ingredient in self.current_recipe.ingredients:
                display_text = f"{ingredient.name}: {ingredient.quantity} {ingredient.unit}"
                self.recipe_current_ingredients_listbox.insert(tk.END, display_text)
        
        # Set remarks/instructions
        if hasattr(self, 'recipe_remarks_text'):
            self.recipe_remarks_text.delete(1.0, tk.END)
            self.recipe_remarks_text.insert(1.0, self.current_recipe.remark)
        
        # Calculate and display nutrition
        self.calculate_recipe_nutrition()
    
    def new_recipe(self):
        #Create a new empty recipe
        self.current_recipe = None
        self.clear_recipe_form()
    
    def delete_recipe(self):
        #Delete selected recipe
        if not hasattr(self, 'recipe_listbox'):
            return
        
        selection = self.recipe_listbox.curselection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a recipe to delete")
            return
        
        index = selection[0]
        if 0 <= index < len(self.filtered_recipes):
            recipe = self.filtered_recipes[index]
            
            # Get recipe name correctly
            if isinstance(recipe, Recipe):
                recipe_name = recipe.name
            elif isinstance(recipe, dict):
                recipe_name = recipe.get('name', 'Unknown')
            else:
                recipe_name = str(recipe)
            
            # Confirm deletion
            if messagebox.askyesno("Confirm Delete",
                                  f"Are you sure you want to delete '{recipe_name}'?"):
                # Remove from both lists
                # Remove from filtered_recipes first
                if index < len(self.filtered_recipes):
                    del self.filtered_recipes[index]
                
                # Find and remove from self.recipes (original list)
                for i, orig_recipe in enumerate(self.recipes):
                    if isinstance(orig_recipe, Recipe) and orig_recipe.name == recipe_name:
                        del self.recipes[i]
                        break
                    elif isinstance(orig_recipe, dict) and orig_recipe.get('name') == recipe_name:
                        del self.recipes[i]
                        break
                
                try:
                    self.save_recipes()
                    # Refresh the display
                    self.filter_recipes()  # This will update the listbox
                    self.clear_recipe_form()
                    self.current_recipe = None
                    messagebox.showinfo("Success", f"Recipe '{recipe_name}' deleted successfully!")
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to delete recipe: {str(e)}")
        else:
            messagebox.showerror("Error", "Invalid recipe selection")

    def update_ingredient_categories(self):
        #Update category dropdown with available ingredient categories
        categories = set()
        for ingredient in self.available_ingredients:
            categories.add(ingredient.category)
        
        sorted_categories = sorted(list(categories))
        if hasattr(self, 'recipe_ing_category_combo'):
            self.recipe_ing_category_combo['values'] = sorted_categories
            if sorted_categories:
                self.recipe_ing_category_var.set(sorted_categories[0])
                self.update_ingredient_list()

    def update_ingredient_list(self, event=None):
        #Update ingredient dropdown based on selected category
        selected_category = self.recipe_ing_category_var.get()
        if not selected_category or not hasattr(self, 'recipe_ingredient_combo'):
            return
        
        # Filter ingredients by category
        filtered_ingredients = []
        for ingredient in self.available_ingredients:
            if ingredient.category == selected_category:
                filtered_ingredients.append(ingredient.name)
        
        self.recipe_ingredient_combo['values'] = filtered_ingredients
        if filtered_ingredients:
            self.recipe_ingredient_var.set(filtered_ingredients[0])

    def clear_recipe_form(self):
        #Clear all recipe editor fields
        if hasattr(self, 'recipe_name_var'):
            self.recipe_name_var.set("")
        
        if hasattr(self, 'recipe_category_var'):
            self.recipe_category_var.set("Other")
        
        if hasattr(self, 'recipe_current_ingredients_listbox'):
            self.recipe_current_ingredients_listbox.delete(0, tk.END)
        
        if hasattr(self, 'recipe_remarks_text'):
            self.recipe_remarks_text.delete(1.0, tk.END)
        
        self.current_recipe = None
        self.calculate_recipe_nutrition()

    def add_ingredient_to_recipe(self):
        #Add selected ingredient to current recipe
        if not hasattr(self, 'recipe_ingredient_var'):
            return
        
        ingredient_name = self.recipe_ingredient_var.get()
        quantity = self.recipe_quantity_var.get()
        unit = self.recipe_unit_var.get()
        
        if not ingredient_name or quantity <= 0:
            messagebox.showwarning("Warning", "Please select an ingredient and enter a valid quantity")
            return
        
        # Find the ingredient in available ingredients
        selected_ingredient = None
        for ing in self.available_ingredients:
            if ing.name == ingredient_name:
                selected_ingredient = ing
                break
        
        if not selected_ingredient:
            messagebox.showerror("Error", "Selected ingredient not found in database")
            return
        
        # Add to ingredients listbox
        display_text = f"{selected_ingredient.name}: {quantity} {unit}"
        if hasattr(self, 'recipe_current_ingredients_listbox'):
            self.recipe_current_ingredients_listbox.insert(tk.END, display_text)
        
        # Recalculate nutrition
        self.calculate_recipe_nutrition()

    def remove_ingredient(self):
        #Remove selected ingredient from recipe
        if not hasattr(self, 'recipe_current_ingredients_listbox'):
            return
        
        selection = self.recipe_current_ingredients_listbox.curselection()
        if not selection:
            messagebox.showwarning("Warning", "Please select an ingredient to remove")
            return
        
        index = selection[0]
        self.recipe_current_ingredients_listbox.delete(index)
        self.calculate_recipe_nutrition()

    def calculate_recipe_nutrition(self):
        #Calculate and display total nutrition for current recipe
        if not hasattr(self, 'recipe_current_ingredients_listbox'):
            return
        
        total_nutrition = {"calories": 0.0, "protein": 0.0, "fat": 0.0, "carbs": 0.0}
        
        if hasattr(self, 'recipe_current_ingredients_listbox'):
            ingredients_text = self.recipe_current_ingredients_listbox.get(0, tk.END)
            
            # Parse each ingredient line and calculate nutrition
            for line in ingredients_text:
                parts = line.split(": ")
                if len(parts) >= 2:
                    name_part = parts[0]
                    qty_unit = parts[1].split(" ", 1)
                    if len(qty_unit) >= 2:
                        try:
                            quantity = float(qty_unit[0])
                            unit = qty_unit[1].strip()
                            
                            # Find matching ingredient
                            for ing in self.available_ingredients:
                                if ing.name == name_part:
                                    multiplier = 1.0
                                    base_factor = 100.0
                                    
                                    # Convert units to standard calculation
                                    match unit.lower():
                                        case "ml":
                                            multiplier = quantity / base_factor
                                        case "tbsp":
                                            multiplier = (quantity * 15) / base_factor
                                        case "piece" | "slice":
                                            multiplier = quantity
                                        case _:  # "g" and any other units
                                            multiplier = quantity / base_factor
                                    
                                    # Add to totals
                                    total_nutrition["calories"] += ing.calories * multiplier
                                    total_nutrition["protein"] += ing.protein * multiplier
                                    total_nutrition["fat"] += ing.fat * multiplier
                                    total_nutrition["carbs"] += ing.carbs * multiplier
                                    break
                        except ValueError:
                            continue
        
        # Update nutrition display variables
        for key, value in total_nutrition.items():
            total = round(value, 2)
            unit = "g" if key != "calories" else "kcal"
            if key in self.recipe_nutrition_vars:
                self.recipe_nutrition_vars[key].set(f"{total} {unit}")
    
    def save_current_recipe(self):
        #Save current recipe to database
        if not hasattr(self, 'recipe_name_var'):
            return
        
        # Get recipe data from form
        name = self.recipe_name_var.get().strip()
        category = self.recipe_category_var.get().strip()
        remark = self.recipe_remarks_text.get(1.0, tk.END).strip() if hasattr(self, 'recipe_remarks_text') else ""
        
        # Validation - meal category is required
        if not category:
            messagebox.showerror("Error", "Please select a meal category")
            return
        
        if not name:
            messagebox.showerror("Error", "Please enter a recipe name")
            return
        
        if not hasattr(self, 'recipe_current_ingredients_listbox'):
            messagebox.showerror("Error", "Please add at least one ingredient")
            return
        
        ingredients_text = self.recipe_current_ingredients_listbox.get(0, tk.END)
        if len(ingredients_text) == 0:
            messagebox.showerror("Error", "Please add at least one ingredient")
            return
        
        # Check for duplicate recipe names
        if not self.current_recipe:  
            for recipe in self.recipes:
                if isinstance(recipe, Recipe) and recipe.name.lower() == name.lower():
                    if messagebox.askyesno("Recipe Exists", 
                                            f"A recipe named '{recipe.name}' already exists.\n"
                                            "Do you want to overwrite it?"):
                        self.recipes = [r for r in self.recipes if not (isinstance(r, Recipe) and r.name.lower() == name.lower())]
                    else:
                        return

        elif self.current_recipe and self.current_recipe.name.lower() != name.lower():
            for recipe in self.recipes:
                if isinstance(recipe, Recipe) and recipe != self.current_recipe and recipe.name.lower() == name.lower():
                    messagebox.showerror("Recipe Exists", 
                                        f"A recipe named '{recipe.name}' already exists.\n"
                                        "Please use a different name.")
                    return

        # Parse ingredients from listbox
        ingredients = []
        for line in ingredients_text:
            parts = line.split(": ")
            if len(parts) >= 2:
                name_part = parts[0]
                qty_unit = parts[1].split(" ", 1)
                if len(qty_unit) >= 2:
                    try:
                        quantity = float(qty_unit[0])
                        unit = qty_unit[1].strip()
                        
                        # Create ingredient objects
                        for ing in self.available_ingredients:
                            if ing.name == name_part:
                                new_ingredient = Ingredient(
                                    name=ing.name,
                                    category=ing.category,
                                    quantity=quantity,
                                    unit=unit,
                                    calories=ing.calories,
                                    protein=ing.protein,
                                    fat=ing.fat,
                                    carbs=ing.carbs
                                )
                                ingredients.append(new_ingredient)
                                break
                    except ValueError:
                        continue
        
        # Update existing recipe or create new one
        if self.current_recipe:
            self.current_recipe.name = name
            self.current_recipe.meal_category = category
            self.current_recipe.ingredients = ingredients
            self.current_recipe.remark = remark
            message = "Recipe updated successfully!"
        else:
            new_recipe = Recipe(name=name, ingredients=ingredients, 
                               remark=remark, meal_category=category)
            self.recipes.append(new_recipe)
            message = "Recipe created successfully!"
        
        # Save to file
        try:
            self.save_recipes()
            self.display_recipes()
            messagebox.showinfo("Success", message)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save recipe: {str(e)}")
    
    def open_weekly_recorder(self):
        #Open the weekly meal recorder interface
        self.setup_weekly_recorder_gui()
    
    def setup_weekly_recorder_gui(self):
        #Create the weekly meal recorder interface
        for widget in self.winfo_children():
            widget.destroy()
        
        self.setup_recorder_gui()
        self.load_current_week_meals()

    def setup_recorder_gui(self):
        #Set up the weekly meal planner GUI
        main_container = ttk.Frame(self, style='Main.TFrame')
        main_container.pack(fill=tk.BOTH, expand=True, padx=30, pady=30)

        # Title section with week range
        title_frame = ttk.Frame(main_container, style='Main.TFrame')
        title_frame.pack(fill=tk.X, pady=(0, 25))

        title_label = tk.Label(title_frame, text="📅 Record Weekly Meals",
                font=FONTS["title"], bg=COLORS["bg"], fg=COLORS["primary"])
        title_label.pack(side=tk.LEFT, anchor="w")

        # Display week range (Monday to Sunday)
        week_end = self.current_week_start + timedelta(days=6)
        week_label_text = f"{self.current_week_start.strftime('%b %d')} - {week_end.strftime('%b %d, %Y')}"
        week_label = tk.Label(title_frame, text=week_label_text,
                font=FONTS["heading"], bg=COLORS["bg"], fg=COLORS["text_light"])
        week_label.pack(side=tk.LEFT, padx=(20, 0), anchor="w")

        StyledButton(title_frame, text="← Back",
                    command=self.go_back_to_selection,
                    style_name='primary').pack(side=tk.RIGHT, anchor="e")

        # Main planner grid for 7 days
        planner_frame = ttk.Frame(main_container, style='Main.TFrame')
        planner_frame.pack(fill=tk.BOTH, expand=True)

        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        meal_types = ["Breakfast", "Lunch", "Dinner"]
        self.day_frames = []
        self.day_meal_vars = {}
        
        # Different colors for each day
        day_colors = ["#ffb3b3", "#ffc2c2", "#ffd1d1", "#ffe0e0", "#ffefef", "#fff5f5", "#ffffff"]

        # Create day frames
        for col_idx, day in enumerate(days):
            day_date = self.current_week_start + timedelta(days=col_idx)
            date_str = day_date.isoformat()
            
            # Create custom style for each day
            day_style = ttk.Style()
            day_style.configure(f'Day{col_idx}.TLabelframe', background=day_colors[col_idx],
                            foreground=COLORS["text_dark"], bordercolor=COLORS["primary"],
                            relief="solid", borderwidth=2)
            day_style.configure(f'Day{col_idx}.TLabelframe.Label', font=FONTS["heading"],
                            background=day_colors[col_idx], foreground=COLORS["text_dark"])
            
            # Create day frame with date label
            day_frame = ttk.LabelFrame(planner_frame, text=f"{day[:3]}\n{date_str}",
                                    style=f'Day{col_idx}.TLabelframe', padding=8, width=200)
            
            # Arrange days in two rows (4+3)
            if col_idx < 4:
                row_num, col_num = 0, col_idx
            else:
                row_num, col_num = 1, col_idx - 4
            
            day_frame.grid(row=row_num, column=col_num, padx=8, pady=8, sticky="nsew")
            self.day_frames.append(day_frame)
            day_frame.meal_vars = {}
            
            # Add meal type dropdowns for each day
            for meal_type in meal_types:
                meal_slot_frame = ttk.Frame(day_frame, style=f'Day{col_idx}.TLabelframe')
                meal_slot_frame.pack(fill=tk.X, pady=6)

                tk.Label(meal_slot_frame, text=meal_type, font=FONTS["body"],
                        bg=day_colors[col_idx], fg=COLORS["text_dark"], width=8).pack(side=tk.LEFT)

                meal_var = tk.StringVar()
                recipe_names = [""] + [recipe.name for recipe in self.recipes if isinstance(recipe, Recipe)]
                recipe_combo = ttk.Combobox(meal_slot_frame, textvariable=meal_var,
                                        values=recipe_names,
                                        width=30, state="readonly", font=FONTS["body"],
                                        style='Custom.TCombobox')
                recipe_combo.pack(side=tk.LEFT, padx=(5, 0), fill=tk.X, expand=True)
                recipe_combo.configure(style='Custom.TCombobox')
                day_frame.meal_vars[meal_type] = meal_var
                
                # Store variables for easy access
                if date_str not in self.day_meal_vars:
                    self.day_meal_vars[date_str] = {}
                self.day_meal_vars[date_str][meal_type] = meal_var
            
            planner_frame.columnconfigure(col_num, weight=1)

        planner_frame.rowconfigure(0, weight=1)
        planner_frame.rowconfigure(1, weight=1)

        # Action buttons on the side
        button_frame = ttk.Frame(planner_frame, style='Main.TFrame')
        button_frame.grid(row=1, column=3, padx=8, pady=8, sticky="nsew")

        button_container = ttk.Frame(button_frame, style='Main.TFrame')
        button_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        save_button = StyledButton(button_container, text="💾 Save",
                                command=self.save_weekly_plan,
                                style_name='primary', width=18)
        save_button.pack(pady=(0, 15))

        clear_button = StyledButton(button_container, text="❌ Clear All",
                                command=self.clear_weekly_plan,
                                style_name='danger', width=18)
        clear_button.pack(pady=(0, 80))

        history_button = StyledButton(button_container, text="📝 Cooking History",
                                    command=self.view_cooking_history,
                                    style_name='warning', width=18)
        history_button.pack()
    
    def load_current_week_meals(self):
        #Load saved meals for current week into planner
        if not hasattr(self, 'day_meal_vars'):
            return
        
        # Clear all meal selections
        for date_str, day_meal_vars in self.day_meal_vars.items():
            for meal_var in day_meal_vars.values():
                meal_var.set("")
        
        week_dates = list(self.day_meal_vars.keys())
        loaded_count = 0
        
        # Load meals for current week dates
        for log in self.meal_logs:
            if log.date in week_dates:
                if log.date in self.day_meal_vars and log.meal_type in self.day_meal_vars[log.date]:
                    self.day_meal_vars[log.date][log.meal_type].set(log.recipe_name)
                    loaded_count += 1
    
    def save_weekly_plan(self):
        #Save weekly meal plan to database
        if not hasattr(self, 'day_meal_vars'):
            return
        
        week_dates = list(self.day_meal_vars.keys())
        
        # Remove existing meals for this week
        self.meal_logs = [log for log in self.meal_logs if log.date not in week_dates]
        
        # Save new meals from planner
        saved_count = 0
        for date_str, day_meal_vars in self.day_meal_vars.items():
            for meal_type, meal_var in day_meal_vars.items():
                recipe_name = meal_var.get().strip()
                if recipe_name:
                    # Get recipe category from the recipe
                    recipe_category = "Other"
                    for recipe in self.recipes:
                        if isinstance(recipe, Recipe) and recipe.name == recipe_name:
                            recipe_category = recipe.meal_category
                            break
                    
                    new_log = MealLog(date_str, recipe_name, meal_type, recipe_category)
                    self.meal_logs.append(new_log)
                    saved_count += 1
        
        self.save_data()
        if saved_count > 0:
            messagebox.showinfo("Success", f"Weekly plan saved with {saved_count} meals")
        else:
            messagebox.showinfo("Info", "No meals were saved")
    
    def clear_weekly_plan(self):
        # Clear all meals from current week planner
        if not hasattr(self, 'day_meal_vars'):
            return
        
        # Check if there are any meals to clear
        has_meals = False
        for date_str, day_meal_vars in self.day_meal_vars.items():
            for meal_var in day_meal_vars.values():
                if meal_var.get().strip():
                    has_meals = True
                    break
            if has_meals:
                break
        
        if not has_meals:
            messagebox.showinfo("Info", "No meals to clear for this week")
            return
        
        # Ask for confirmation
        if not messagebox.askyesno("Confirm Clear",
                                  "Are you sure you want to clear ALL meals from this week?\n"
                                  "This will remove all saved meals for the current week."):
            return
        
        # Clear UI selections
        for date_str, day_meal_vars in self.day_meal_vars.items():
            for meal_var in day_meal_vars.values():
                meal_var.set("")
        
        # Calculate which dates to remove from database
        week_dates = list(self.day_meal_vars.keys())
        original_count = len(self.meal_logs)
        
        # Remove only meals for this week's dates
        self.meal_logs = [log for log in self.meal_logs if log.date not in week_dates]
        
        removed_count = original_count - len(self.meal_logs)
        
        if removed_count > 0:
            try:
                self.save_data()
                messagebox.showinfo("Success", f"Cleared {removed_count} meals from this week")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save changes: {str(e)}")
        else:
            messagebox.showinfo("Info", "No meals were cleared")

    def view_cooking_history(self):
        #Display cooking history interface
        for widget in self.winfo_children():
            widget.destroy()
        
        main_container = ttk.Frame(self, style='Main.TFrame')
        main_container.pack(fill=tk.BOTH, expand=True, padx=30, pady=30)
        
        # Title section
        title_frame = ttk.Frame(main_container, style='Main.TFrame')
        title_frame.pack(fill=tk.X, pady=(0, 20))
        
        tk.Label(title_frame, text="📊 Cooking History",
                font=FONTS["title"],
                bg=COLORS["bg"],
                fg=COLORS["primary"]).pack(side=tk.LEFT, anchor="w")
        
        StyledButton(title_frame, text="← Back",
                    command=self.open_weekly_recorder,
                    style_name='primary').pack(side=tk.RIGHT)
        
        # Search/filter section
        filter_frame = ttk.Frame(main_container, style='Main.TFrame')
        filter_frame.pack(fill=tk.X, pady=(0, 15))
        
        search_frame = ttk.Frame(filter_frame, style='Main.TFrame')
        search_frame.pack(side=tk.LEFT, expand=True)
        
        tk.Label(search_frame, text="🔍 Search:",
                font=FONTS["body"],
                bg=COLORS["bg"],
                fg=COLORS["text_light"]).pack(side=tk.LEFT, padx=(0, 10))
        
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var,
                            width=40, font=FONTS["body"])
        search_entry.pack(side=tk.LEFT, padx=(0, 15))
        search_entry.bind("<KeyRelease>", lambda e: self.search_history_in_window())
        
        StyledButton(filter_frame, text="🔄 Show All",
                    command=self.show_all_history_in_window,
                    style_name='primary').pack(side=tk.LEFT, padx=5)
        
        # History treeview (table) - MODIFIED to remove servings and add meal category
        tree_frame = ttk.Frame(main_container)
        tree_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        columns = ("Date", "Day", "Meal", "Recipe", "Category")
        self.history_tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=15)
        
        # Configure columns
        column_configs = [
            ("Date", 100, "center"),
            ("Day", 80, "center"),
            ("Meal", 100, "center"),
            ("Recipe", 200, "center"),
            ("Category", 120, "center"),
        ]
        
        for col, width, anchor in column_configs:
            self.history_tree.heading(col, text=col)
            self.history_tree.column(col, width=width, anchor=anchor)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.history_tree.yview)
        self.history_tree.configure(yscrollcommand=scrollbar.set)
        
        self.history_tree.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")
        
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
        
        # Action buttons
        btn_frame = ttk.Frame(main_container, style='Main.TFrame')
        btn_frame.pack(fill=tk.X)
        
        StyledButton(btn_frame, text="🗑️Delete Selected",
                    command=self.delete_selected_history,
                    style_name='danger').pack(side=tk.LEFT, padx=5)
        
        self.show_all_history_in_window()
    
    def search_history_in_window(self):
        #Filter cooking history based on search term
        if not hasattr(self, 'history_tree'):
            return
        
        # Clear current display
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)
        
        search_term = self.search_var.get().lower()
        
        # Filter and display matching logs
        for log in self.meal_logs:
            if (search_term in log.date.lower() or
                search_term in log.recipe_name.lower() or
                search_term in log.meal_type.lower() or
                search_term in log.meal_category.lower()):
                try:
                    date_obj = datetime.date.fromisoformat(log.date)
                    day_name = date_obj.strftime("%A")
                    self.history_tree.insert("", tk.END, values=(
                        log.date, day_name, log.meal_type,
                        log.recipe_name, log.meal_category
                    ))
                except ValueError:
                    continue
    
    def show_all_history_in_window(self):
        #Display all cooking history records
        if not hasattr(self, 'history_tree'):
            return
        
        # Clear current display
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)
        
        # Sort by date (newest first)
        sorted_logs = sorted(self.meal_logs, key=lambda x: x.date, reverse=True)
        
        # Add all logs to treeview
        for log in sorted_logs:
            try:
                date_obj = datetime.date.fromisoformat(log.date)
                day_name = date_obj.strftime("%A")
                self.history_tree.insert("", tk.END, values=(
                    log.date, day_name, log.meal_type,
                    log.recipe_name, log.meal_category
                ))
            except ValueError:
                continue
    
    def delete_selected_history(self):
        #Delete selected history record
        if not hasattr(self, 'history_tree'):
            return
        
        selection = self.history_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a record first")
            return
        
        # Get selected item data
        item = selection[0]
        values = self.history_tree.item(item, 'values')
        if not values or len(values) < 5:
            messagebox.showerror("Error", "Invalid record selected")
            return
        
        date_val = values[0]
        recipe_name = values[3]
        meal_type = values[2]
        
        # Find matching log in database
        found_index = -1
        for i, log in enumerate(self.meal_logs):
            if (log.date == date_val and
                log.recipe_name == recipe_name and
                log.meal_type == meal_type):
                found_index = i
                break
        
        # Confirm and delete
        if found_index >= 0:
            if messagebox.askyesno("Confirm",
                                f"Delete this meal record?\nDate: {date_val}\nRecipe: {recipe_name}\nMeal: {meal_type}"):
                del self.meal_logs[found_index]
                self.save_data()
                self.load_current_week_meals()
                
                # Refresh display
                current_search = self.search_var.get()
                if current_search:
                    self.search_history_in_window()
                else:
                    self.show_all_history_in_window()
        else:
            messagebox.showerror("Error", "Record not found in database")

class StyledButton(ttk.Button):
    #Custom styled button with different color schemes
    
    def __init__(self, parent, **kwargs):
        style_name = kwargs.pop('style_name', 'primary')
        super().__init__(parent, **kwargs)

        # Apply appropriate style based on style_name parameter
        match style_name:
            case 'primary': self.configure(style='Primary.TButton')
            case 'secondary': self.configure(style='Secondary.TButton')
            case 'danger': self.configure(style='Danger.TButton')
            case 'warning': self.configure(style='Warning.TButton')
            case _: self.configure(style='Primary.TButton')