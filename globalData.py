# ********************************* global variable class
class globalVar():
    def __init__(self):
        self.currentUser = None

    def set_currentUser(self,n):
        self.currentUser = n

    def get_currentUser(self):
        return self.currentUser
shareVar = globalVar()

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

RECIPE_CATEGORIES = [ 
    "Main Course", "Side Dish", "Appetizer",
    "Dessert", "Snack", "Beverage", "Other"
]