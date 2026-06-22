# modules
import customtkinter as ctk
import matplotlib.pyplot as plt
from tkinter import messagebox

class DashboardWindow(ctk.CTkToplevel):
    def __init__(self, parent, db):
        super().__init__(parent)

        self.db = db

        self.title("Analytics Dasboard")
        self.geometry("1000x700")

        self.create_widgets()
    
    def create_widgets(self):
        self.stats_box = ctk.CTkTextbox(
            self,
            width=900,
            height=250
        )

        self.stats_box.pack(
            pady = 20
        )

        self.load_stats()

        self.wpm_button = ctk.CTkButton(
            self,
            text="Show WPM Graph",
            command=self.show_wpm_graphs
        )

        self.wpm_button.pack(
            pady=10
        )

        self.acc_button = ctk.CTkButton(
            self,
            text="Show Accuracy Graph",
            command=self.show_accuracy_graph
        )

        self.acc_button.pack(
            pady=10
        )

        self.export_button = ctk.CTkButton(
            self,
            text="Export CSV",
            command=self.export_csv
        )

        self.export_button.pack(
            pady=10
        )
    

    def load_stats(self):
        weekly = self.db.get_weekly_data() or (0,0,0)
        monthly = self.db.get_monthly_data() or (0,0,0)

        text = ""

        text += "=== WEEKLY ===\n"

        text += f"Average WPM: {weekly[0] or 0:.2f}\n"
        text += f"Average Accuracy: {weekly[1] or 0:.2f}%\n"
        text += f"Tests: {weekly[2] or 0}\n\n"

        text += "=== MONTHLY ===\n"

        text += f"Average WPM: {monthly[0]}\n"
        text += f"Average Accuracy: {monthly[1]}\n"
        text += f"Tests: {monthly[2]}\n"

        self.stats_box.insert(
            "1.0",
            text
        ) 

    def show_wpm_graphs(self):
        data = self.db.get_progress_data()

        if not data:
            return
        
        dates = []
        wpm_values = []

        for row in data:
            dates.append(row[0])
            wpm_values.append(row[1])

        plt.figure(figsize=(10,5))

        plt.plot(
            dates,
            wpm_values,
            marker=0
        )

        plt.title("WPM Progress")

        plt.xlabel("Session")

        plt.ylabel("WPM")

        plt.grid()

        plt.show()
    
    def show_accuracy_graph(self):
        data = self.db.get_progress_data()

        if not data:
            return

        dates = []
        accuracy = []

        for row in data:

            dates.append(row[0])

            accuracy.append(row[2])

        plt.figure(figsize=(10,5))

        plt.plot(
            dates,
            accuracy,
            marker="o"
        )

        plt.title("Accuracy Progress")

        plt.xlabel("Session")

        plt.ylabel("Accuracy")

        plt.grid()

        plt.show()
    
    def export_csv(self):
        self.db.export_csv()

        messagebox.showinfo(
            "Export Complete",
            "typing_history.csv berhasil dibuat"
        )
    

