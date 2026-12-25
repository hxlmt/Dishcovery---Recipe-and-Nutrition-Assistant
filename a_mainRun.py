from app_paths import initialize_storage, resource_path
initialize_storage()
import tkinter as tk
from globalData import *
from aPg1_main import *
from aPg2_recipe import *
from aPg3_edit import *
from aPg4_igd import *
from aPg5_shopList import *
import os
import json
from tkinter import messagebox
#qwertyuiopqwertyuiopqwertyuio



# check json file opened or not
def checkJson():
    usersFile = "users.json"
    if not os.path.isfile(usersFile):
        with open(usersFile,'w', encoding='utf-8') as file1:
            json.dump({},file1,indent=4)


    recipeFile = "recipes.json" 
    if not os.path.isfile(recipeFile):
        with open(recipeFile,'w', encoding='utf-8') as file2:
            json.dump({},file2,indent=4)

checkJson()

# ********************************* main window setup class
##==================== Ui part ====================
class setup():
    def __init__(self):
        self.allPage = tk.Tk()
        self.allPage.title('Recipe & Nutrition Assistant App')
        self.allPage.geometry('1000x600')
        self.allPage.resizable(False, False)

        # Pg1 - main menu
        self.mainMenu_frame = mainMenu(self.allPage)
        self.mainMenu_frame.config(bg='#262626')
        self.mainMenu_frame.pack(fill="both", expand=True)    #set mainMenu as default page
        
        clickframe1 = tk.Frame(self.mainMenu_frame, width=355, height=310, bg="#4d4d4d",cursor='hand2')
        clickframe1.place(relx=0.07,y=190)
        clickframe1.bind('<Button-1>', lambda e: [self.refresh_recipe_viewer(), 
                                                self.showFrame(self.mainMenu_frame, self.recipeMenu_frame)])
        
        clickframe2 = tk.Frame(self.mainMenu_frame, width=475, height=176, bg="#4d4d4d",cursor='hand2')
        clickframe2.place(relx=0.45,y=190)
        clickframe2.bind('<Button-1>', lambda e: self.showEditMenu()) 

        clickframe3 = tk.Frame(self.mainMenu_frame, width=224, height=110, bg="#4d4d4d",cursor='hand2')
        clickframe3.place(relx=0.45,y=390)
        clickframe3.bind('<Button-1>',lambda e:self.showFrame(self.mainMenu_frame,self.igdMenu_frame))

        clickframe4 = tk.Frame(self.mainMenu_frame, width=224, height=110, bg="#4d4d4d",cursor='hand2')
        clickframe4.place(relx=0.7,y=390)
        clickframe4.bind('<Button-1>',lambda e:self.showFrame(self.mainMenu_frame,self.shopList_frame))

        # click frame 1
        welcomeLabel = tk.Label(clickframe1,text=f'Welcome back,\n{shareVar.currentUser}\nCheck out your recipes!'
                                ,bg='#4d4d4d',fg='#ffffff',justify='left',font=('Arial',10,'bold'))
        welcomeLabel.place(x=10,y=10)
        recipeimg = tk.PhotoImage(file=str(resource_path('imgstore/recipeIcon.png')))
        recipeimglbl = tk.Label(clickframe1,image=recipeimg,bg='#4d4d4d')
        recipeimglbl.place(relx=0.5,rely=0.45,anchor='center')
        recipeimglbl.image = recipeimg
        myrecipeClick = tk.Label(clickframe1,text='My Recipe',bg='#4d4d4d',fg='#99ffff',font=('Courier',20,'bold'))
        myrecipeClick.place(relx=0.5,rely=0.7,anchor='center')

        # click frame 2
        textLabel = tk.Label(clickframe2,text='Cuztomize your own recipe.',
                             bg='#4d4d4d',fg='#ffffff',justify='left',font=('Arial',10,'bold'))
        textLabel.place(x=10,y=10)
        editimg = tk.PhotoImage(file=str(resource_path('imgstore/editIcon.png')))
        editimglbl = tk.Label(clickframe2,image=editimg,bg='#4d4d4d')
        editimglbl.place(relx=0.3,rely=0.6,anchor='center')
        editimglbl.image = editimg 
        editCreateClick = tk.Label(clickframe2,text='Manage Recipe\n-------------\nRecord Meal',cursor='hand2',
                                   bg='#4d4d4d',fg='#99ffff',font=('Courier',15,'bold'),justify='left')
        editCreateClick.place(relx=0.65,rely=0.6,anchor='center')

        # click frame 3
        igdimg = tk.PhotoImage(file=str(resource_path('imgstore/igdIcon.png')))
        igdimglbl = tk.Label(clickframe3,image=igdimg,bg='#4d4d4d')
        igdimglbl.place(relx=0.5,rely=0.5,anchor='center')
        igdimglbl.image = igdimg

        # click frame 4
        shoppingimg = tk.PhotoImage(file=str(resource_path('imgstore/shoppingIcon.png')))
        shoppingimglbl = tk.Label(clickframe4,image=shoppingimg,bg='#4d4d4d')
        shoppingimglbl.place(relx=0.5,rely=0.5,anchor='center')
        shoppingimglbl.image = shoppingimg

        for child in clickframe1.winfo_children():
            child.bind("<Button-1>", lambda e:self.showFrame(self.mainMenu_frame,self.recipeMenu_frame))

        for child in clickframe2.winfo_children():
            child.bind('<Button-1>',lambda e:self.showFrame(self.mainMenu_frame,self.editMenu_frame))

        for child in clickframe3.winfo_children():
            child.bind('<Button-1>',lambda e:self.showFrame(self.mainMenu_frame,self.igdMenu_frame))

        for child in clickframe4.winfo_children():
            child.bind('<Button-1>',lambda e:self.showFrame(self.mainMenu_frame,self.shopList_frame))
        
        tk.Frame(self.mainMenu_frame, width=760, height=35,bg='#ffb3b3').place(relx=0.07,rely=0.88)
        logoutBtn = tk.Button(self.mainMenu_frame,text='Logout',bg='#ffb3b3',fg='#000000',font=('courier',11,'bold'),
                              bd=5,relief='flat',command=self.logout).place(relx=0.85,rely=0.88)

        # Pg2 - recipe menu 
        self.recipeMenu_frame = recipeMenu(self.allPage) 
        self.recipeMenu_frame.config(bg='#262626')
        self.recipeMenu_frame.set_back_callback(lambda: self.showFrame(self.recipeMenu_frame, self.mainMenu_frame)
)
        # Pg3 - edit & add recipe 
        self.editMenu_frame = editMenu(self.allPage)
        self.editMenu_frame.config(bg='#262626')
        self.editMenu_frame.set_current_user(shareVar.currentUser)

        self.editMenu_frame.set_back_callbacks(
            back_to_main=lambda: self.showFrame(self.editMenu_frame, self.mainMenu_frame),
            back_to_selection=lambda: self.editMenu_frame.setup_main_menu()
        )

        # Pg4 - ingredient list
        self.igdMenu_frame = igdMenu(self.allPage)
        self.igdMenu_frame.config(bg='#262626')
        backBtn3 = tk.Button(self.igdMenu_frame,text='Back to Menu',command=lambda:self.showFrame(self.igdMenu_frame,self.mainMenu_frame))
        backBtn3.place(relx=0.9,y=20)

        # Pg5 - shopping list
        self.shopList_frame = Application(self.allPage, controller=self)
        self.allPage.mainloop()

    #==================== ====================
    ##==================== Function part ====================

    def showEditMenu(self): 
        """Display edit menu page"""
        # Set current user and refresh data
        self.editMenu_frame.set_current_user(shareVar.currentUser)
        self.editMenu_frame.setup_main_menu()  # Reset main menu interface
        self.showFrame(self.mainMenu_frame, self.editMenu_frame)

    def saveBtn_click(self):
        self.editMenu_frame.save()
        self.recipeMenu_frame.update_recipeList()
        self.shopList_frame.update_shopList()
        if self.editMenu_frame.back == True:
           self.showFrame(self.editMenu_frame,self.editMenu_frame)

    def ifNotSaveYet(self):
        recipe_name = self.editMenu_frame.name_var.get()
        if recipe_name != '' or self.editMenu_frame.igdCardStore != []:
            save = messagebox.askyesnocancel('','This recipe is not saved.\nDo you want to save?')
            if save is True:
                self.editMenu_frame.save()
            elif save is False:
                self.editMenu_frame.reset()
                self.editMenu_frame.loadOption_var.set('')
                self.showFrame(self.editMenu_frame,self.mainMenu_frame)
            else:
                return
        else:
            self.editMenu_frame.reset()
            self.editMenu_frame.loadOption_var.set('')
            self.showFrame(self.editMenu_frame,self.mainMenu_frame)

    def deleteBtn(self):
        to_delete_data = self.editMenu_frame.loadOption_var.get()
        self.currentUser = shareVar.get_currentUser()
        with open('recipes.json','r', encoding='utf-8') as f: 
            data = json.load(f)
        if self.currentUser in data and to_delete_data in data[self.currentUser]:
            delete_msg = messagebox.askyesno('Delete recipe',f'Do you want to delete {to_delete_data}?')
            if delete_msg == True:
                del data[self.currentUser][to_delete_data]
                with open('recipes.json','w', encoding='utf-8') as f: 
                    json.dump(data,f,indent=4)
                self.editMenu_frame.reset()
                self.editMenu_frame.loadOption_var.set('')
                self.recipeMenu_frame.update_recipeList()
                self.shopList_frame.update_shopList()
                self.showFrame(self.editMenu_frame,self.mainMenu_frame) 
                messagebox.showinfo('Recipe deleted',f'{to_delete_data} deleted.')
                self.editMenu_frame.update_loadOption()
            else:
                return
        else:
            messagebox.showerror('','Please select recipe.')
            return

    def showFrame(self, from_frame, to_frame):
        from_frame.pack_forget()
        to_frame.pack(fill="both", expand=True)

        if hasattr(to_frame, "on_show"):
            to_frame.on_show()


    def refresh_recipe_viewer(self): 
        """Refresh the recipe viewer when switching to it"""
        if hasattr(self.recipeMenu_frame, 'load_recipes'):
            self.recipeMenu_frame.load_recipes()
            
    def logout(self):
        logoutMsg = messagebox.askyesno('Logout','Do you want to LOGOUT?')
        if logoutMsg == True:
            shareVar.set_currentUser(None)
            self.allPage.destroy()
            LoginRegister = loginRegister()
        else:
            return

# ********************************* login and register class
class loginRegister():
    def __init__(self):
        #==================== Ui part ====================
        # window create
        self.start = tk.Tk()
        self.start.title('Dishcovery')
        self.start.geometry('350x500')
        self.start.resizable(False, False)

        # login frame
        self.loginFrame = tk.Frame(self.start,bg='#262626')
        self.loginFrame.pack(fill="both", expand=True)

        self.loginUsername_var = tk.StringVar()
        self.loginPw_var = tk.StringVar()
        
        login_lbl = tk.Label(self.loginFrame,text='LOGIN',bg='#262626',
                             fg='#ffb3b3',font=('Courier',40,'bold')).place(relx=0.5,y=80,anchor='center')
        username_lbl = tk.Label(self.loginFrame,text='Username',bg='#262626',fg='#ffffff').place(relx=0.5,y=140,anchor='center')
        self.username_enter1 = tk.Entry(self.loginFrame,textvariable=self.loginUsername_var,
                                  width=25,font=('Arial',10,'bold'))
        self.username_enter1.place(relx=0.5,y=160,anchor='center')
        self.username_enter1.focus()
        pw_lbl = tk.Label(self.loginFrame,text='Password',bg='#262626',fg='#ffffff').place(relx=0.5,y=190,anchor='center')
        self.pw_enter1 = tk.Entry(self.loginFrame,textvariable=self.loginPw_var,show='*',
                            width=25,font=('Arial',10,'bold'))
        self.pw_enter1.place(relx=0.5,y=210,anchor='center')
        login_btn = tk.Button(self.loginFrame,text='Login',bg='#ffb3b3',fg='#000000',font=('courier',11,'bold'),
                              bd=5,relief='flat',command=self.loginFunc).place(relx=0.5,y=270,anchor='center')
        register_click = tk.Label(self.loginFrame,text='New User ?\nRegister Now',fg='#66B2FF',cursor='hand2',bg='#262626')
        register_click.place(relx=0.5,y=340,anchor='center')
        register_click.bind("<Button-1>",self.show_register)

        self.loginFrame.pack()

        #register frame
        self.registerFrame = tk.Frame(self.start,bg='#ffb3b3')
        
        self.regUsername_var = tk.StringVar()
        self.regPw_var = tk.StringVar()
        
        register_lbl = tk.Label(self.registerFrame,text='REGISTER',bg='#ffb3b3',
                             fg='#262626',font=('Courier',35,'bold')).place(relx=0.5,y=80,anchor='center')
        username_lbl = tk.Label(self.registerFrame,text='Username',bg='#ffb3b3',fg='#000000').place(relx=0.5,y=140,anchor='center')
        self.username_enter2 = tk.Entry(self.registerFrame,textvariable=self.regUsername_var,
                                  width=25,font=('Arial',10,'bold'))
        self.username_enter2.place(relx=0.5,y=160,anchor='center')
        pw_lbl = tk.Label(self.registerFrame,text='Password',bg='#ffb3b3',fg='#000000').place(relx=0.5,y=190,anchor='center')
        self.pw_enter2 = tk.Entry(self.registerFrame,textvariable=self.regPw_var,show='*',
                                  width=25,font=('Arial',10,'bold'))
        self.pw_enter2.place(relx=0.5,y=210,anchor='center')
        register_btn = tk.Button(self.registerFrame,text='Register',bg='#000000',fg='#ffb3b3',font=('courier',11,'bold'),
                              bd=5,relief='flat',command=self.registerFunc).place(relx=0.5,y=270,anchor='center')
        login_click = tk.Label(self.registerFrame,text='Im not New User!',fg='#0080ff',bg='#ffb3b3',cursor='hand2')
        login_click.place(relx=0.5,y=340,anchor='center')
        login_click.bind("<Button-1>",self.show_login)

        for widget in (self.username_enter1, self.pw_enter1):
            widget.bind("<Return>", self.goto_next1)

        self.show_login

        self.start.mainloop()

    def show_login(self,event):
        self.registerFrame.pack_forget()
        self.loginFrame.pack(fill="both", expand=True)
        self.username_enter1.focus()
        for widget in (self.username_enter1, self.pw_enter1):
            widget.bind("<Return>", self.goto_next1)
            
    def show_register(self,event):
        self.loginFrame.pack_forget()
        self.registerFrame.pack(fill="both", expand=True)
        self.username_enter2.focus()
        for widget in (self.username_enter2, self.pw_enter2):
            widget.bind("<Return>", self.goto_next2)

    def goto_next1(self,event):
        event.widget.tk_focusNext().focus()
        return "break" 
    def goto_next2(self,event):
        event.widget.tk_focusNext().focus()
        return "break" 

    #==================== ====================
    ##==================== Function part ====================

    def readUsers(self):
        with open('users.json','r', encoding='utf-8') as f:
            return json.load(f)

    def saveUsers(self,users):
        with open('users.json','w', encoding='utf-8') as f:
            json.dump(users,f,indent=4)

    # login function
    def loginFunc(self):
        username = self.loginUsername_var.get()
        pw = self.loginPw_var.get()

        users = self.readUsers()

        if username in users and users[username] == pw:
            shareVar.set_currentUser(username)
            messagebox.showinfo('Login Successful',f'Welcome back,{shareVar.currentUser}')
            self.start.destroy()
            Setup = setup()
        else:
            messagebox.showerror('Login Failed','Invalid username or password.')
            self.username_enter1.focus()
            return
        
    # register function
    def registerFunc(self):
        username = self.regUsername_var.get()
        pw = self.regPw_var.get()
        usernameLen = len(username)

        if username == '' or pw == '':
            messagebox.showerror('Register Failed','Username and Password cannot be empty!')
            self.username_enter2.focus()
            return
        elif usernameLen > 30:
            messagebox.showerror('Register Failed','Your username is too long!\nMaximum 30 character.')
            self.username_enter2.focus()
            return
        
        users = self.readUsers()

        if username in users:
            messagebox.showerror('Invalid Username','This Username has been used.')
            self.username_enter2.focus()
            return
        
        users[username] = pw
        self.saveUsers(users)
        messagebox.showinfo('Register Successful','You can login now')
        self.show_login(None)

if __name__ == "__main__":
    import sys
    if len(sys.argv) == 3 and sys.argv[1] == "--self-test":
        from smoke_verify import run
        raise SystemExit(0 if run(sys.argv[2]) else 1)
    LoginRegister = loginRegister()
