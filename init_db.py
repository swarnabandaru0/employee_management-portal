import sqlite3

conn=sqlite3.connect("notes.db")

with open("scheme.sql") as f:
    conn.executescript(f.read())

    conn.commit()
    conn.close()


    print("Database initialized sucessfully.")

