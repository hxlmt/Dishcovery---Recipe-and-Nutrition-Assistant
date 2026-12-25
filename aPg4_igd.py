import tkinter as tk
import json
from globalData import *
from app_paths import resource_path
from nutrition import nutrient_values

class igdMenu(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        
        tk.Label(self, text="Ingredient",bg='#262626',fg='#ffb3b3',font=('Courier',22,'bold')).place(x=10,y=10)

        with open(resource_path('PartA_ingredient.json'),'r', encoding='utf-8') as f:
            self.data = json.load(f)

        bgBorder = tk.Frame(self,width=1000,height=80,bg='#4d4d4d')
        bgBorder.place(x=0,y=60)

        self.igdCategory = list(self.data.keys())

        #canvas scrollbar
        canvas1 = tk.Canvas(self,bg='#262626',highlightthickness=0,bd=0)
        scrollbar1 = tk.Scrollbar(self, orient="vertical", command=canvas1.yview)
        canvas1.configure(yscrollcommand=scrollbar1.set)

        canvas1.place(x=50, y=160, width=900, height=420)
        scrollbar1.place(x=970, y=165, height=410)

        self.listArea_frame = tk.Frame(canvas1,bg='#262626')
        canvas1.create_window((0, 0), window=self.listArea_frame, anchor="nw")

        def on_configure(event):
          canvas1.configure(scrollregion=canvas1.bbox("all"))

        self.listArea_frame.bind("<Configure>", on_configure)

        self.cardStorage = []

        self.search_var = tk.StringVar()
        searchBar = tk.Entry(bgBorder,textvariable=self.search_var,width=43,font=10)
        searchBar.place(x=80,y=25)
        searchBar.config(fg='#ffb3b3',bg='#262626')

        searchButton = tk.Button(bgBorder, text="Search",font=("Courier", 10,'bold'),fg='#ffffff',bg='#4d4d4d',command=self.search_items)
        searchButton.place(x=620, y=25)
        self.selection_var = tk.StringVar(value='-')
        filterLabel = tk.Label(bgBorder,text='Filter:',font=("Courier", 10,'bold'),fg='#ffffff',bg='#4d4d4d')
        filterLabel.place(x=700,y=27)
        filter = tk.OptionMenu(bgBorder,self.selection_var,'-',*self.igdCategory)
        filter.config(font=("Courier", 10,'bold'),bg='#4d4d4d',fg='#ccffff',highlightthickness=0,bd=0)
        filter.place(x=775,y=25)

        self.selection_var.trace_add('write',self.cardUpdate)
        self.cardUpdate()

    def create_card(self,parent,item,category):
        item = dict(item, **nutrient_values(item))
        igdCard = tk.Frame(parent,bg='white',width=880,height=100)
        igdCard.pack(pady=5, padx=5, fill="x")
        #card name
        card_name = tk.Label(igdCard, text=f'{item["name"]}',bg="white",fg="#111827", font=("Courier", 20, "bold"))
        card_name.place(relx=0.1,y=10)
        #card calory
        card_calory = tk.Label(igdCard,text=f'{item["calories"]}kcal',bg='white',font=("Arial", 20,'bold'),fg='#2563eb',justify='right')
        card_calory.place(relx=0.9,y=10,anchor='n')
        #100g
        #quantity
        card_qty = tk.Label(igdCard,text=f'{item["quantity"]} {item["unit"]}',bg="white",fg="#6b7280", font=("Arial", 10))
        card_qty.place(relx=0.1,y=45)
        #card category
        card_category = tk.Label(igdCard,text=f'{category}', bg="white",fg="#6b7280", font=("Arial", 10),justify='right')
        card_category.place(relx=0.9,y=45,anchor='n')
        #card nutrition
        card_nutrition = tk.Label(igdCard,text=f'Protein: {item['protein']}g          Fat: {item['fat']}g          Carbs: {item['carbs']}g',
                                 bg="white", fg="#374151", font=("Arial", 10))
        card_nutrition.place(relx=0.1,y=70)
        return(igdCard)
    
    def search_items(self):
        query = self.search_var.get().strip().lower()
        query2 = self.search_var.get().strip().lower().replace(' ','_')
        for igdCard in self.cardStorage:
            igdCard.destroy()
        self.cardStorage.clear()
        if query == '':
            self.cardUpdate()
            return
        found = False
        for cat, items in self.data.items():
            for item in items:
                if query in cat.lower() or query2 in cat.lower() or query in item['name'].lower():
                    paired = self.create_card(self.listArea_frame,item,cat)
                    self.cardStorage.append(paired)
                    found = True
        if not found:
            notFound = tk.Label(self,text='Oops! 0 result found.\n\nMissing Ingredient?\nTry to find replacement with type filter.',
                                fg='#ff6666',bg='#262626',font=('Courier',15,))
            notFound.place(relx=0.5,rely=0.5,anchor='center')
            self.cardStorage.append(notFound)
    
    def cardUpdate(self,*args):
        for igdCard in self.cardStorage:
            igdCard.destroy()
        self.cardStorage.clear()
        selected = self.selection_var.get()
        if selected == '-':
            for cat, items in self.data.items():
                for item in items:
                    paired = self.create_card(self.listArea_frame,item,cat)
                    self.cardStorage.append(paired)
        else:
            for item in self.data[selected]:
                paired = self.create_card(self.listArea_frame,item,selected)
                self.cardStorage.append(paired)