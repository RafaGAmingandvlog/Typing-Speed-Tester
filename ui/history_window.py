import customtkinter as ctk


class HistoryWindow(ctk.CTkToplevel):

    def __init__(self, parent, db):
        super().__init__(parent)

        self.db = db

        self.title("History")
        self.geometry("1000x600")

        self.textbox = ctk.CTkTextbox(
            self,
            width=950,
            height=550
        )

        self.textbox.pack(
            padx=10,
            pady=10,
            fill="both",
            expand=True
        )

        self.load_history()

    def load_history(self):

        self.textbox.delete("1.0", "end")

        results = self.db.get_all_results()

        if not results:
            self.textbox.insert(
                "end",
                "No history found."
            )
            return

        for row in results:
            self.textbox.insert(
                "end",
                f"{row}\n"
            )