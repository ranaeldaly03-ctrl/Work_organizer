import sqlite3

db = sqlite3.connect("work_organizer.db",
    check_same_thread=False)

cursor = db.cursor()