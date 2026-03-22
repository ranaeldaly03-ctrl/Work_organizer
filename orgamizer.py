import sqlite3

db = sqlite3.connect("work_organizer.db")
cursor = db.cursor()

cursor.execute(""" 
CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT,
    password TEXT,
    profile_image TEXT)""")



cursor.execute("""
CREATE TABLE IF NOT EXISTS items(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    user_id INTERGER) """)


cursor.execute(""" 
CREATE TABLE IF NOT EXISTS notes(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    context TEXT,
    item_id INTEGER)""")   



cursor.execute("""
CREATE TABLE IF NOT EXISTS files(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    file_path TEXT,
    item_id INTEGER) """) 



cursor.execute("""
CREATE TABLE IF NOT EXISTS appointments(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    date TEXT,
    item_id INTEGER,
    user_id INTEGER) """)        



db.commit()
db.close()

print("Database created✅")