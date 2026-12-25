import json
import os
from tkinter import *
from tkinter import messagebox, simpledialog
from tkinter.font import Font
import math
from globalData import *
import uuid
import copy

# load recipes from a json file for all users based on format
def load_recipes_from_json(json_path="recipes.json"):
    if not os.path.exists(json_path):
        messagebox.showwarning("Warning", f"{json_path} not found!")
        return {}
    try:
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError:
        messagebox.showerror("Error", f"{json_path} contains invalid JSON.")
        return {}
    except Exception as e:
        messagebox.showerror("Error", f"Failed to load {json_path}:\n{e}")
        return {}
    
    recipes = {}
    for user_id, user_recipes in data.items():
        recipes[user_id] = {}
        for recipe_name, recipe_info in user_recipes.items():
            ingredients = []
            for ing in recipe_info.get("ingredients", []):
                if isinstance(ing, dict):
                    ingredients.append({
                        "name": ing.get("name", ""),
                        "quantity": ing.get("quantity", 1),
                        "unit": ing.get("unit", "")
                    })
            recipes[user_id][recipe_name] = ingredients
    return recipes

# Global variable to hold all recipes
RECIPES = load_recipes_from_json()

# Define all colors used
COLORS = {
    "primary": "#ffb3b3",          
    "primary_light": "#ff9999",    
    "primary_dark": "#ff6666",     
    "success": "#73AB84",          
    "success_light": "#8FCBA3",
    "danger": "#ff4d4d",           
    "danger_light": "#ff6666",
    "text_dark": "#000000",        
    "text_medium": "#ffffff",      
    "text_white": "#ffffff",
    "bg": "#262626",               
    "card_bg": "#333333",          
    "card_shadow": "#444444",      
    "accent_gold": "#FFD166",
}
#Read shopping list data from JSON file, return empty list if file not found
def read_data():
    if os.path.exists('shopping_list.json'):
        try:
            with open('shopping_list.json','r', encoding='utf-8') as file:
                return json.load(file)
        except json.JSONDecodeError:
            messagebox.showerror("Error", "shopping_list.json contains invalid JSON.")
            return []
        except Exception as e:
            messagebox.showerror("Error", f"Failed to read shopping_list.json:\n{e}")
            return []
    else:
        return []
shopping_list=read_data()

# -------------------- Scrollable Frame --------------------
#Save shopping list data to JSON file
def save_data(data):
    try:
        with open('shopping_list.json','w', encoding='utf-8') as file:
            json.dump(data, file, indent=4)
    except Exception as e:
        messagebox.showerror("Error", f"Failed to save shopping list:\n{e}")

#scrollable frame widget
class ScrollableFrame(Frame):
    def __init__(self, container, *args, **kwargs):
        super().__init__(container, *args, **kwargs)
        # Canvas to hold scrollable content
        self.canvas = Canvas(self, highlightthickness=0, bg=COLORS["bg"])
        # Vertical scrollbar
        self.scrollbar = Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = Frame(self.canvas, bg=COLORS["bg"])
        # Bind frame size to update scroll region
        self.scrollable_frame.bind("<Configure>",lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas_frame = self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        # Mouse wheel scroll
        self.canvas.bind("<Enter>", lambda e: self.canvas.bind_all("<MouseWheel>", self._on_mousewheel))
        self.canvas.bind("<Leave>", lambda e: self.canvas.unbind_all("<MouseWheel>"))
        self.canvas.bind("<Configure>", self._frame_width)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")
        
    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")
    
    def _frame_width(self, event):
        #Adjust the canvas width to match the frame width
        self.canvas.itemconfig(self.canvas_frame, width=event.width)

#Custom button with hover effect and configurable colors, font, and padding
class ModernButton(Button):
    def __init__(self, parent, text="", command=None, bg_color=COLORS["primary"], text_color=COLORS["text_dark"], hover_color=COLORS["primary_light"], font_size=11, bold=True, padding_x=20, padding_y=10, **kwargs):
        self.bg_color = bg_color
        self.hover_color = hover_color
        font_weight = "bold" if bold else "normal"
        font = ("Arial", font_size, font_weight)
        super().__init__(parent,text=text,command=command,bg=bg_color,fg=text_color,font=font,relief="flat",bd=0,cursor="hand2",**kwargs)
        self.config(padx=padding_x, pady=padding_y)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
    
    def _on_enter(self, e): #Change background color on mouse hover
        self['background'] = self.hover_color
    
    def _on_leave(self, e): #Restore background color when mouse leaves
        self['background'] = self.bg_color

# -------------------- Progress Bar --------------------
#Custom progress bar widget
class ProgressBar(Frame):
    def __init__(self, parent, width=300, height=20, *args, **kwargs):
        super().__init__(parent, *args, **kwargs)
        self.width = width
        self.height = height
        self.value = 0
        self.canvas = Canvas(self, width=width, height=height, highlightthickness=0, bg=COLORS["card_bg"])
        self.canvas.pack()
        self.background = self.canvas.create_rectangle(2, 2, width-2, height-2,fill=COLORS["card_bg"],outline=COLORS["primary"],width=1)
        self.progress = self.canvas.create_rectangle(2, 2, 2, height-2,fill=COLORS["primary"],outline="")
        self.text = self.canvas.create_text(width/2, height/2,text="0%",fill=COLORS["text_dark"],font=("Arial", 10, "bold"))
    
    #update progress value
    def set_value(self, value): 
        self.value = max(0, min(100, value))
        progress_width = 2 + (self.width - 4) * (self.value / 100)
        self.canvas.coords(self.progress, 2, 2, progress_width, self.height-2)
        self.canvas.itemconfig(self.text, text=f"{int(self.value)}%")
        if self.value < 30:
            self.canvas.itemconfig(self.progress, fill=COLORS["danger"])
        elif self.value < 70:
            self.canvas.itemconfig(self.progress, fill=COLORS["primary_light"])
        else:
            self.canvas.itemconfig(self.progress, fill=COLORS["success"])

class Application(Frame):
    def __init__(self,parent,controller):
        self.current_user_id = shareVar.get_currentUser()
        super().__init__(parent)
        self.controller=controller
        self.configure(bg=COLORS["bg"])
        self.title_font = Font(family="Segoe UI", size=24, weight="bold")
        self.subtitle_font = Font(family="Segoe UI", size=16, weight="bold")
        self.text_font = Font(family="Segoe UI", size=11)
        self.homepage()
    
    #Remove all widgets from the frame.
    def clear(self):
        for w in self.winfo_children():
            w.destroy()

#-------------------- Home Page ------------------
    def homepage(self):
        # Filter lists for current user
        user_lists = [(i, lst) for i, lst in enumerate(shopping_list) if lst.get("user_id") == self.current_user_id]
        self.clear()
        # Main container
        main_container = Frame(self, bg=COLORS["bg"])
        main_container.pack(fill="both", expand=True,padx=20)
        # Header section
        header_frame = Frame(main_container, bg=COLORS["bg"])
        header_frame.pack(fill="x", pady=20)
        backMenu_button = ModernButton(header_frame,text="← Back",command=lambda: self.controller.showFrame(self, self.controller.mainMenu_frame),font_size=10,padding_x=12,padding_y=6)
        backMenu_button.pack(side="left")
        title_label = Label(header_frame, text="🛒 Smart Shopping List", font=self.title_font, bg=COLORS["bg"], fg=COLORS["primary"])
        title_label.pack(side="left",padx=10)
        # Stats and progress bar
        stats_frame = Frame(main_container, bg=COLORS["card_bg"], highlightbackground=COLORS["primary"], highlightthickness=2, relief="flat", bd=1)
        stats_frame.pack(fill="x", pady=(0,20))
        total_lists = len(user_lists)
        completed_lists = sum(1 for _, lst in user_lists if all(item["checked"] for item in lst["items"]))
        progress_percentage = (completed_lists / total_lists * 100) if total_lists > 0 else 0
        stats_label = Label(stats_frame, text=f"📊 {total_lists} Lists • {completed_lists} Completed", font=self.subtitle_font, bg=COLORS["card_bg"], fg=COLORS["text_white"])
        stats_label.pack(pady=10)
        progress_bar = ProgressBar(stats_frame, width=400, height=25)
        progress_bar.pack(pady=(0, 10))
        progress_bar.set_value(progress_percentage)
         # Display all user's lists
        lists_frame = Frame(main_container, bg=COLORS["bg"])
        lists_frame.pack(fill="both", expand=True)
        lists_label = Label(lists_frame, text="Your Lists", font=self.subtitle_font, bg=COLORS["bg"], fg=COLORS["primary"])
        lists_label.pack(anchor="w", pady=(0, 10))
        if user_lists:
            lists_container = ScrollableFrame(lists_frame)
            lists_container.pack(fill="both", expand=True)
            for real_index, lst in user_lists:
                self._create_list_card(lists_container.scrollable_frame, real_index, lst)
        else:
            # Display empty state if no lists
            empty_card = Frame(lists_frame, bg=COLORS["card_bg"], height=150,relief="flat", highlightbackground=COLORS["primary"], highlightthickness=2)
            empty_card.pack(fill="x", pady=10)
            empty_card.pack_propagate(False)
            empty_content = Frame(empty_card, bg=COLORS["card_bg"])
            empty_content.place(relx=0.5, rely=0.5, anchor="center")
            empty_icon = Label(empty_content, text="🛒", font=("Arial", 36),bg=COLORS["card_bg"], fg=COLORS["text_white"])
            empty_icon.pack()
            empty_label = Label(empty_content, text="No shopping lists yet.\nCreate your first one!",font=self.text_font, bg=COLORS["card_bg"], fg=COLORS["text_white"], justify="center")
            empty_label.pack(pady=10)
        # Button to generate new list
        button_frame = Frame(main_container, bg=COLORS["bg"])
        button_frame.pack(fill="x", pady=(20, 0))
        ModernButton(button_frame, text="➕ Generate New List",command=self.selectRecipe).pack(pady=10)

# -------------------- List Card Creation --------------------
    # Create a card UI for a single shopping list on homepage. Shows list title, completion stats, mini progress bar, and action buttons.
    def _create_list_card(self, parent, index, lst):
        card_frame = Frame(parent, bg=COLORS["card_bg"], highlightbackground=COLORS["primary"],highlightthickness=2,relief="flat", bd=1, padx=15, pady=10)
        card_frame.pack(fill="x", pady=8)
        card_frame.pack_propagate(False)
        card_frame.configure(height=110)
        total_items = len(lst["items"])
        checked_items = sum(1 for item in lst["items"] if item["checked"])
        completion = (checked_items / total_items * 100) if total_items > 0 else 0
        info_frame = Frame(card_frame, bg=COLORS["card_bg"])
        info_frame.pack(side="left", fill="both", expand=True)
        # Display title with checkmark if all completed
        title_text = lst["title"]
        if checked_items == total_items and total_items > 0:
            title_text = f"✓ {title_text}"
            status_color = COLORS["success"]
        else:
            status_color = COLORS["text_white"]
        title_label = Label(info_frame, text=title_text, font=("Arial", 13, "bold"), bg=COLORS["card_bg"], fg=status_color, anchor="w")
        title_label.pack(anchor="w", pady=(0, 5))
        stats_label = Label(info_frame, text=f"📝 {checked_items}/{total_items} items completed",font=self.text_font, bg=COLORS["card_bg"], fg=COLORS["text_white"], anchor="w")
        stats_label.pack(anchor="w")
        mini_progress = ProgressBar(info_frame, width=200, height=15)
        mini_progress.pack(anchor="w", pady=5)
        mini_progress.set_value(completion)
        # Action buttons: Open & Delete
        button_frame = Frame(card_frame, bg=COLORS["card_bg"])
        button_frame.pack(side="right", padx=(10, 0))
        ModernButton(button_frame, text="Open", bg_color=COLORS["primary"], hover_color=COLORS["primary_light"],command=lambda list_id=lst["id"]: self.open_list(list_id),font_size=10, padding_x=15, padding_y=5).pack(side="left", padx=2)
        ModernButton(button_frame, text="Delete", bg_color=COLORS["danger"], hover_color=COLORS["danger_light"],command=lambda list_id=lst["id"]: self.delete_list(list_id),font_size=10, padding_x=15, padding_y=5).pack(side="left", padx=2)
        
# ---------------- DELETE LIST ----------------
#Delete a shopping list by ID for the current user
    def delete_list(self, list_id):
        try:
            # confirm to delete
            confirm = messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this shopping list?")
            if not confirm:
                return
            # delete list
            for i in range(len(shopping_list)-1, -1, -1):
                if shopping_list[i]["id"] == list_id and shopping_list[i]["user_id"] == self.current_user_id:
                    del shopping_list[i]
                    break
            if hasattr(self, "current_list_id"):
                del self.current_list_id
            save_data(shopping_list)
            self.homepage()

        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete shopping list:\n{e}")

#-------------------- Recipe Selection ------------------  
# Display all recipes for the current user and allow selection for shopping list generation 
    def selectRecipe(self):
        global RECIPES
        RECIPES = load_recipes_from_json()
        self.clear()
        main_container = Frame(self, bg=COLORS["bg"])
        main_container.pack(fill="both", expand=True, padx=20, pady=20)
        # Header section with back button
        title_frame = Frame(main_container, bg=COLORS["bg"])
        title_frame.pack(fill="x", pady=(0, 20))
        back_button = ModernButton(title_frame, text="← Back",command=self.homepage, font_size=10, padding_x=10, padding_y=5)
        back_button.pack(side="left")
        title_label = Label(title_frame, text="📝 Select Recipes", font=self.title_font, bg=COLORS["bg"], fg=COLORS["primary"])
        title_label.pack(side="left", padx=10)
        # Search bar to filter recipes by keyword
        search_frame = Frame(main_container, bg=COLORS["card_bg"], pady=15, padx=20,relief="flat", highlightbackground=COLORS["primary"], highlightthickness=2)
        search_frame.pack(fill="x", pady=(0, 20))
        Label(search_frame, text="🔍 Search Recipes:", font=self.subtitle_font, fg=COLORS["text_white"], bg=COLORS["card_bg"]).pack(side="left", padx=(0, 10))
        self.search_var = StringVar()
        self.search_var.trace("w", lambda *args: self.create_recipe_cards())
        search_entry = Entry(search_frame, textvariable=self.search_var, font=self.text_font, fg=COLORS["text_dark"],insertbackground=COLORS["primary"],relief="flat", bd=1, width=30, bg=COLORS["primary"])
        search_entry.pack(side="left", padx=(0, 10))
        # Scrollable container for recipe cards
        self.cards_container = ScrollableFrame(main_container)
        self.cards_container.pack(fill="both", expand=True)       
        # Dictionary to hold BooleanVar for each recipe checkbox
        self.recipe_vars = {}
        self.create_recipe_cards()
        # Button to generate shopping list from selected recipes
        ModernButton(main_container, text="🚀 Generate Shopping List",font_size=12,command=self.generate_list).pack(pady=20)

    #-------------------- Create Recipe Cards ------------------  
    # Generate recipe cards based on search filter 
    # Clear previous cards
    def create_recipe_cards(self):
        self.recipe_vars.clear()
        for w in self.cards_container.scrollable_frame.winfo_children():
            w.destroy()
        keyword = self.search_var.get().lower()
        user_recipes = RECIPES.get(self.current_user_id, {})  #get current user's recipes
        filtered_recipes = [r for r in user_recipes if keyword in r.lower()]
        if not filtered_recipes:
            # Display message if no recipes match search
            empty_label = Label(self.cards_container.scrollable_frame,text="No recipes found.",font=self.subtitle_font,bg=COLORS["card_bg"],fg=COLORS["text_white"],pady=50)
            empty_label.pack()
            return
        for recipe in filtered_recipes:
            # Create a card for each filtered recipe
            self._create_recipe_card(recipe, user_recipes[recipe])

    #Generate recipe cards based on search filter
    def _create_recipe_card(self, recipe, ingredients):
        var = BooleanVar()
        self.recipe_vars[recipe] = var
        card = Frame(self.cards_container.scrollable_frame, bg=COLORS["card_bg"], relief="flat", bd=1)
        card.pack(fill="x", padx=5, pady=8)
        canvas = Canvas(card, bg=COLORS["card_bg"], height=70)
        canvas.pack(fill="x")
        canvas.create_rectangle(0, 0, 1000, 70, fill=COLORS["card_bg"], outline=COLORS["primary"])
        check_btn = Checkbutton(card, variable=var, bg=COLORS["card_bg"], fg=COLORS["text_white"],activebackground=COLORS["card_bg"], activeforeground=COLORS["text_white"],selectcolor=COLORS["primary_light"],highlightthickness=0, cursor="hand2")
        canvas.create_window(20, 35, window=check_btn)
        canvas.create_text(60, 25, text=recipe, anchor="w", font=("Arial", 12, "bold"), fill=COLORS["text_white"])
        # Ingredients list displayed as text
        ingredients_text = ", ".join([f"{ing['name']} ({ing['quantity']}{ing['unit']})" for ing in ingredients])
        canvas.create_text(60, 45, text=f"📦 {ingredients_text}", anchor="w", font=("Arial", 9), fill=COLORS["text_medium"], width=500)

#-------------------- Generate List ------------------  
# Merge selected recipes into a single shopping list.
#Combines ingredient quantities if duplicates exist.
    def generate_list(self):
        try:
            selected = [r for r, v in self.recipe_vars.items() if v.get()]
            if not selected:
                messagebox.showwarning("Error", "Please select at least one recipe.")
                return
            merged = {} 
            for r in selected:
                for ing in RECIPES[self.current_user_id][r]:
                    key = (ing["name"], ing.get("unit", ""))
                    qty = ing.get("quantity", 1)
                    unit = ing.get("unit", "")
                    if key in merged:
                        merged[key]["quantity"] += qty
                    else:
                        merged[key] = {"quantity": qty, "unit": unit}
            items = []
            for (name, unit), info in merged.items():
                qty = info["quantity"]
                items.append({
                    "id": str(uuid.uuid4()),
                    "name": f"{name} ({qty}{unit})".strip(),
                    "checked": False
                })
            self.generated_title = ", ".join(selected)
            self.generated_items = items
            self.show_generated_page()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate shopping list:\n{e}")



#-------------------- Show Generated List ------------------
#Display the generated shopping list with editable title and item checkboxes.
    def show_generated_page(self):
        self.clear()
        main_container = Frame(self, bg=COLORS["bg"])
        main_container.pack(fill="both", expand=True, padx=20, pady=20)
        title_frame = Frame(main_container, bg=COLORS["bg"])
        title_frame.pack(fill="x", pady=(0, 20))
        ModernButton(title_frame, text="← Back", command=self.selectRecipe, font_size=10, padding_x=10, padding_y=5).pack(side="left")
        title_label = Label(title_frame, text="🛒 Generated Shopping List", font=self.title_font, bg=COLORS["bg"], fg=COLORS["primary"])
        title_label.pack(side="left", padx=10)
        # Editable title entry
        title_edit_frame = Frame(main_container, bg=COLORS["card_bg"], pady=10, padx=15,highlightbackground=COLORS["primary"], highlightthickness=2)
        title_edit_frame.pack(fill="x", pady=(0, 15))
        Label(title_edit_frame, text="List Title:", font=self.subtitle_font, fg=COLORS["text_white"], bg=COLORS["card_bg"]).pack(side="left")
        self.title_var = StringVar(value=self.generated_title)
        title_entry = Entry(title_edit_frame, textvariable=self.title_var,font=self.text_font, width=40, relief="flat",bg=COLORS["card_bg"],fg=COLORS["text_white"],insertbackground=COLORS["primary"])
        title_entry.pack(side="left", padx=10)
        # List items
        list_frame = Frame(main_container, bg=COLORS["card_bg"], relief="flat", bd=1,highlightbackground=COLORS["primary"], highlightthickness=2)
        list_frame.pack(fill="both", expand=True)
        scrollable_list = ScrollableFrame(list_frame)
        scrollable_list.pack(fill="both", expand=True, padx=10, pady=10)
        for item in self.generated_items:
            item_frame = Frame(scrollable_list.scrollable_frame, bg=COLORS["card_bg"],highlightbackground=COLORS["primary"],highlightthickness=1)
            item_frame.pack(fill="x", pady=3)
            var = BooleanVar(value=item["checked"])
            check = Checkbutton(item_frame, variable=var, text=item["name"],font=self.text_font, fg=COLORS["text_white"], bg=COLORS["card_bg"],anchor="w", cursor="hand2", selectcolor=COLORS["primary_light"],activebackground=COLORS["card_bg"], activeforeground=COLORS["text_white"],highlightthickness=0,command=lambda i=item["id"], v=var: self._update_generated_item(i, v))
            check.pack(side="left", fill="x", expand=True)
        # Button to save list
        button_frame = Frame(main_container, bg=COLORS["bg"])
        button_frame.pack(fill="x", pady=(20, 0))
        ModernButton(button_frame, text="💾 Save Shopping List",font_size=12,command=self.save_generated_list).pack()

    #Update the checked status of generated shopping list items 
    def _update_generated_item(self, item_id, var):
        for item in self.generated_items:
            if item["id"] == item_id:
                item["checked"] = var.get()
                break
        
    #Save the generated shopping list to storage.
    #Each list has a unique ID and belongs to the current use
    def save_generated_list(self):
        self.generated_title = self.title_var.get().strip()
        if not self.generated_title:
            messagebox.showwarning("Invalid Title", "Please enter a title for your shopping list.")
            return
        shopping_list.append({"id": str(uuid.uuid4()),"user_id": self.current_user_id,"title": self.generated_title,"items": copy.deepcopy(self.generated_items)})
        save_data(shopping_list)
        self.homepage()

    #-------------------- Open List ------------------
    #Open an existing shopping list for viewing and editing
    def open_list(self, list_id):
        self.clear()
        self.current_list_id = list_id ## Store the current list ID
        #Find the shopping list object for the current user
        lst = next((l for l in shopping_list if l["id"] == list_id and l["user_id"] == self.current_user_id), None)
        if lst is None:
            messagebox.showerror("Error", "Shopping list not found.")
            self.homepage()
            return
        main_container = Frame(self, bg=COLORS["bg"])
        main_container.pack(fill="both", expand=True, padx=20, pady=20)
        header_frame = Frame(main_container, bg=COLORS["bg"])
        header_frame.pack(fill="x", pady=(0, 20))
        ModernButton(header_frame, text="← Back",command=self.homepage,font_size=10, padding_x=10, padding_y=5).pack(side="left")
        title_label = Label(header_frame, text=lst["title"], font=self.title_font,bg=COLORS["bg"], fg=COLORS["primary"])
        title_label.pack(side="left", padx=10)
        # Rename button
        actions_frame = Frame(header_frame, bg=COLORS["bg"])
        actions_frame.pack(side="right")
        ModernButton(actions_frame, text="✏️ Rename",command=lambda: self.rename_list(list_id),font_size=10, padding_x=10, padding_y=5).pack(side="left", padx=2)
        # Stats & Progress
        stats_frame = Frame(main_container, bg=COLORS["card_bg"], pady=10, padx=15,highlightbackground=COLORS["primary"],highlightthickness=2)
        stats_frame.pack(fill="x", pady=(0, 15))
        total_items = len(lst["items"])
        checked_items = sum(1 for item in lst["items"] if item["checked"])
        completion = (checked_items / total_items * 100) if total_items > 0 else 0
        # Display completed items count
        self.stats_label = Label(stats_frame, text=f"📊 {checked_items}/{total_items} items completed",font=self.subtitle_font, bg=COLORS["card_bg"], fg=COLORS["text_white"])
        self.stats_label.pack(side="left")
        # Progress bar showing completion percentage
        self.progress_bar = ProgressBar(stats_frame, width=200, height=20)
        self.progress_bar.pack(side="right")
        self.progress_bar.set_value(completion)
        # List items container
        list_frame = Frame(main_container, bg=COLORS["card_bg"], relief="flat", bd=1, highlightbackground=COLORS["primary"],highlightthickness=2)
        list_frame.pack(fill="both", expand=True)
        scrollable_list = ScrollableFrame(list_frame)
        scrollable_list.pack(fill="both", expand=True, padx=10, pady=10)
        # Add each item as a checkbox with delete button
        for item in lst["items"]:
            item_frame = Frame(scrollable_list.scrollable_frame, bg=COLORS["card_bg"],highlightbackground=COLORS["primary"], highlightthickness=1)
            item_frame.pack(fill="x", pady=3)
            var = BooleanVar(value=item["checked"])
            check = Checkbutton(item_frame, variable=var, text=item["name"],font=self.text_font, fg=COLORS["text_white"], bg=COLORS["card_bg"],anchor="w", cursor="hand2", selectcolor=COLORS["primary_light"],activebackground=COLORS["card_bg"], activeforeground=COLORS["text_white"],highlightthickness=0,command=lambda i=item["id"], v=var: self._update_item_state(i, v))
            check.pack(side="left", fill="x", expand=True)
            # Delete button
            delete_btn = ModernButton(item_frame, text="✕", bg_color=COLORS["danger"],
                                    hover_color=COLORS["danger_light"],
                                    command=lambda i=item["id"]: self.delete_item_by_id(i),
                                    font_size=9, padding_x=8, padding_y=3)
            delete_btn.pack(side="right", padx=(5,0))

        #Button to add new item
        ModernButton(main_container, text="➕ Add New Item",command=lambda: self.add_item(list_id)).pack(pady=20)

# -------------------- Update Item Completion Status --------------------
    def _update_item_state(self, item_id,var):
        try:
            lst = next((l for l in shopping_list if l["id"] == self.current_list_id and l["user_id"] == self.current_user_id), None)
            if not lst:
                return
            for item in lst["items"]:
                if item["id"] == item_id:
                    item["checked"] = var.get()
                    break
            save_data(shopping_list)
            total_items = len(lst["items"])
            checked_items = sum(1 for item in lst["items"] if item["checked"])
            completion = (checked_items / total_items * 100) if total_items > 0 else 0
            self.progress_bar.set_value(completion)
            self.stats_label.config(text=f"📊 {checked_items}/{total_items} items completed")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update item status:\n{e}")

    # ---------------- ADD ITEM ----------------
    def add_item(self, list_id):
        try:
            new_item = simpledialog.askstring("Add item", "Enter new ingredient:")
            if not new_item:
                return
            for lst in shopping_list:
                if lst["id"] == list_id and lst["user_id"] == self.current_user_id:
                    lst["items"].append({"id": str(uuid.uuid4()),"name": new_item,"checked": False})
                    break
            save_data(shopping_list)
            self.open_list(list_id)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add new item:\n{e}")

    # ---------------- DELETE ITEM ----------------
    def delete_item_by_id(self, item_id):
        try:
            lst = next((l for l in shopping_list if l["id"] == self.current_list_id and l["user_id"] == self.current_user_id), None)
            if not lst:
                messagebox.showerror("Error", "Shopping list not found.")
                return
            lst["items"] = [item for item in lst["items"] if item["id"] != item_id]
            save_data(shopping_list)
            self.open_list(self.current_list_id)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete item:\n{e}")

    # ---------------- RENAME TITLE ----------------
    def rename_list(self, list_id):
        try:
            new_title = simpledialog.askstring("Rename", "Enter new title:")
            if not new_title:
                return
            for lst in shopping_list:
                if lst["id"] == list_id and lst["user_id"] == self.current_user_id:
                    lst["title"] = new_title
                    break
            save_data(shopping_list)
            self.open_list(list_id)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to rename list:\n{e}")
