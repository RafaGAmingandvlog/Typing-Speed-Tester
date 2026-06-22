import sqlite3
import csv

DB_NAME = "database/typing.db"

class DatabaseManager:
    def __init__(self):
        self.create_table()

    def connect(self):
        return sqlite3.connect(DB_NAME)
    
    def create_table(self):
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute(""" 
        CREATE TABLE IF NOT EXISTS test_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT,
            wpm REAL,
            cpm REAL,
            accuracy REAL,
            errors INTEGER,
            score INTEGER,
            rank TEXT,
            grade TEXT,
            badge TEXT,
            duration REAL      
        )
        """)
    
        conn.commit()
        conn.close()
    
    def save_result(
        self,
        date,
        wpm,
        cpm,
        accuracy,
        errors,
        score,
        rank,
        grade,
        badge,
        duration
    ):

        conn = self.connect()

        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO test_results(
            date,
            wpm,
            cpm,
            accuracy,
            errors,
            score,
            rank,
            grade,
            badge,
            duration
        )
        VALUES(?,?,?,?,?,?,?,?,?,?)
        """, (
            date,
            wpm,
            cpm,
            accuracy,
            errors,
            score,
            rank,
            grade,
            badge,
            duration
        ))

        conn.commit()
        conn.close()

    def get_all_results(self):

        conn = self.connect()
        cursor = conn.cursor()

        cursor.execute("""
        SELECT * FROM test_results
        ORDER BY id DESC
        """)

        data = cursor.fetchall()

        conn.close()

        return data

    def get_statistics(self):

        conn = self.connect()
        cursor = conn.cursor()

        cursor.execute("""
        SELECT
            COUNT(*),
            MAX(wpm),
            MAX(accuracy),
            AVG(wpm),
            AVG(accuracy),
            SUM(duration)
        FROM test_results
        """)

        result = cursor.fetchone()

        conn.close()

        return result

    def clear_history(self):

        conn = self.connect()
        cursor = conn.cursor()

        cursor.execute("DELETE FROM test_results")

        conn.commit()
        conn.close()
    
    def get_progress_data(self):
        conn = self.connect()
        cursor = conn.cursor()

        cursor.execute("""
        SELECT
            date,
            wpm,
            cpm,
            accuracy
        FROM test_results
        ORDER BY id
        """)

        data = cursor.fetchall()
        conn.close()

        return data
    
    def get_weekly_data(self):
        conn = self.connect()

        cursor = conn.cursor()

        cursor.execute("""
        SELECT
           AVG(wpm),
           AVG(accuracy),
           COUNT(*)
        FROM test_results
        WHERE date >= datetime('now', '-7 days')
        """)

        data = cursor.fetchone()
        conn.close()

        return data
    
    def get_monthly_data(self):
        conn = self.connect()
        cursor = conn.cursor()

        cursor.execute("""
        SELECT
           AVG(wpm),
           AVG(accuracy),
           COUNT(*)
        FROM test_results
        WHERE date >= datetime('now', '-30 days')
        """)

        result = cursor.fetchone()
        conn.close()

        return result
    
    def export_csv(self):
        data = self.get_all_results()

        with open(
            "typing_history.csv",
            "w",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.writer(file)

            writer.writerow([
                "Date",
                "WPM",
                "CPM",
                "Accuracy",
                "Errors",
                "Score",
                "Rank",
                "Grade",
                "Badge",
                "Duration"
            ])

            for row in data:
                writer.writerow(row[1:])
    
    