import tkinter as tk
from app_paths import resource_path

class mainMenu(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        
        icon = tk.PhotoImage(file=str(resource_path('imgstore/icon.png')))

        iconlbl = tk.Label(self,image=icon,bg='#262626')
        iconlbl.place(relx=0.07,y=58)
        iconlbl.image = icon
        title = tk.Label(self,text=' D I S H C O V E R Y ',font=('Courier',40,'bold'),bg='#ffb3b3',fg='#000000')
        title.place(relx=0.24,y=55)
        subtitle = tk.Label(self,text='b e t t e r  d i s h    b e t t e r  h e a l t h',font=('Courier',15,'bold'),bg='#262626',fg='#ff9d9c')
        subtitle.place(relx=0.29,y=135)
