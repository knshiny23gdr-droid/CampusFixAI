CAMPUSFIXAI - SETUP GUIDE
=========================

FILES
-----
app.py          Main Flask application
database.py     SQLite database functions
requirements.txt Flask dependency
campusfix.db    Created automatically when the app first runs

OPEN IN VS CODE
---------------
1. Extract CampusFixAI.zip to a folder, for example Desktop/CampusFixAI.
2. Open VS Code.
3. Choose File > Open Folder.
4. Select the extracted CampusFixAI folder.
5. Open Terminal > New Terminal.

CHECK PYTHON
------------
In the VS Code terminal, type:

    py --version

If a Python version appears, continue. If not, install Python 3 from:
https://www.python.org/downloads/

On Windows, select "Add Python to PATH" during installation if that option appears.

INSTALL FLASK
-------------
Type:

    py -m pip install -r requirements.txt

RUN THE PROJECT
---------------
Type:

    py app.py

Keep the terminal open while using the app.

OPEN IN YOUR BROWSER
--------------------
Home page:
http://127.0.0.1:5000

Admin dashboard:
http://127.0.0.1:5000/admin

Report a problem:
http://127.0.0.1:5000/report

Track a complaint:
http://127.0.0.1:5000/track

STOP THE SERVER
---------------
Click inside the terminal and press Ctrl + C.

IMPORTANT
---------
The database is created automatically on the first run. Because this is a fresh
project folder, it starts with no old complaints. To keep complaints from an
older laptop, copy that laptop's campusfix.db file into this folder before
running the project for the first time.

PRIORITY NOTE
-------------
Priority is currently detected using simple keyword rules in the description.
It is not a trained machine-learning model. Duplicate detection checks exact
matches of category and description.
