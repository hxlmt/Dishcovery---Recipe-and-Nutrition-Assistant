===============================================================================
Recipe and Nutrition Assistant Application  - README
===============================================================================

===============================================================================
FILE STRUCTURE
===============================================================================

MAIN EXECUTABLE FILE:
----------------------
**Main.py** - THIS IS THE MAIN FILE TO EXECUTE

To start the application, run:
    python Main.py

IMAGE FILES:
---------------------------- All images used in the software
1. user.png
2. tax.png
3. settings.png
4. piggy-bank.png
5. pie-chart.png
6. FundWiseLogo.png
7. Fundwise.png
8. expenses.png
9. expense_tracker_icon.png
10. FundWiseLogo.ico

CONFIGURATION FILES:
--------------------
11. marsh.json       - Color theme definitions (must exist in same directory)

DATA FILES):
----------------------------
12. Data.json       - User credentials database
13. Budget.json		- Budget database
14. expense.json 	- expense tracker database
15. Self_goals.json	- savings goals database
16. Feedback.json	- Database for feedbacks made by users



===============================================================================
INSTALLATION REQUIREMENTS
===============================================================================

PYTHON VERSION:
---------------
- Python 3.8 or higher required
- Check your version: python --version

REQUIRED LIBRARIES:
-------------------
The following Python libraries MUST be installed before running:

1. customtkinter  - Modern GUI framework
2. matplotlib     - For charts and graphs
3. pillow         - Image processing (required by customtkinter)

INSTALLATION COMMAND:
---------------------
Run this command in your terminal/command prompt:

    pip install customtkinter matplotlib pillow

OR install individually:

    pip install customtkinter
    pip install matplotlib
    pip install pillow

VERIFY INSTALLATION:
--------------------
To verify libraries are installed correctly:

    python -c "import customtkinter; import matplotlib; import PIL; print('All libraries installed successfully!')"

If you see "All libraries installed successfully!", you're ready to run!

===============================================================================
HOW TO RUN THE APPLICATION
===============================================================================

STEP 1: EXTRACT FILES
----------------------
Extract all files to the same directory.
All files must be in the same folder to be able to run

STEP 2: INSTALL LIBRARIES
--------------------------
Open terminal/command prompt and run:
    pip install customtkinter matplotlib pillow

STEP 3: RUN THE APPLICATION
----------------------------
Navigate to the project directory in terminal:
    cd path/to/Folder (This is an example, replace path/to/Folder with the path to your folder)

Run the main file:
    python run.py
