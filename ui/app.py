# Modules
import customtkinter as ctk
import time
from texts import get_random_text
from tkinter import messagebox
from database.database import DatabaseManager
from ui.history_window import HistoryWindow
from datetime import datetime
from ui.dashboard_window import DashboardWindow

# Class
class TypingSpeedTester(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Typing Speed Tester")
        self.geometry("900x600")

        ctk.set_appearance_mode("dark")

        self.start_time = None
        self.test_text = get_random_text()
        self.test_duration = 60
        self.time_left = self.test_duration
        self.timer_running = False
        self.bind("<Control-r>", lambda e: self.restart_test())
        self.bind("<Control-Return>", lambda e: self.finish_test())
        self.live_wpm = 0
        self.live_cpm = 0
        self.live_accuracy = 0
        self.live_errors = 0
        self.db = DatabaseManager()
        self.db.get_all_results()
        self.db.get_statistics()

        self.error_map = {
            "a" : {
                "errors":3,
                "total":25
            }
        }

        self.update_interval = 100

        self.create_widgets()
        self.update_summary()

    def create_widgets(self):
        self.main_frame = ctk.CTkFrame(self)
        self.main_frame.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

        # LEFT FRAME
        self.left_frame = ctk.CTkFrame(
            self.main_frame,
            width = 250
        )
        self.left_frame.pack(
            side="left",
            fill="y",
            padx=(0,10)
        )

        # RIGHT FRAME
        self.right_frame = ctk.CTkFrame(
            self.main_frame
        )
        self.right_frame.pack(
            side="right",
            fill="both",
            expand=True
        )

        # SIDEBAR WIDGETS
        self.title_label = ctk.CTkLabel(
            self.left_frame,
            text="Typing Speed Tester",
            font=("Arial", 24, "bold")
        )
        self.title_label.pack(pady=15)

        self.summary_label = ctk.CTkLabel(
        self.left_frame,
        text="Loading..."
        )
        self.summary_label.pack(pady=5)

        self.theme_switch = ctk.CTkSwitch(
            self.left_frame,
            text="Dark Mode",
            command=self.toggle_theme
        )
        self.theme_switch.pack(pady=5)

        self.timer_label = ctk.CTkLabel(
            self.left_frame,
            text=f"Time Left: {self.time_left}s"
        )
        self.timer_label.pack(pady=5)

        self.status_label = ctk.CTkLabel(
            self.left_frame,
            text="Ready"
        )
        self.status_label.pack(pady=5)

        self.char_label = ctk.CTkLabel(
            self.left_frame,
            text="Characters: 0/0"
        )
        self.char_label.pack(pady=5)

        self.duration_menu = ctk.CTkOptionMenu(
            self.left_frame,
            values=["15","30","60","120"],
            command=self.change_duration
        )
        self.duration_menu.pack(pady=10)

        # ======================
        # BUTTON SECTION
        # ======================

        self.dashboard_button = ctk.CTkButton(
            self.left_frame,
            text="Dashboard",
            command=self.open_dashboard
        )
        self.dashboard_button.pack(
            fill="x",
            padx=10,
            pady=3
        )

        self.history_button = ctk.CTkButton(
            self.left_frame,
            text="History",
            command=self.open_history
        )
        self.history_button.pack(
            fill="x",
            padx=10,
            pady=3
        )

        self.clear_button = ctk.CTkButton(
            self.left_frame,
            text="Clear History",
            command=self.clear_history
        )
        self.clear_button.pack(
            fill="x",
            padx=10,
            pady=3
        )

        self.finish_button = ctk.CTkButton(
            self.left_frame,
            text="Finish Test",
            command=self.finish_test
        )
        self.finish_button.pack(
            fill="x",
            padx=10,
            pady=3
        )

        self.restart_button = ctk.CTkButton(
            self.left_frame,
            text="Restart",
            command=self.restart_test
        )
        self.restart_button.pack(
            fill="x",
            padx=10,
            pady=3
        )

        # ======================
        # PLAYER INFO
        # ======================

        self.rank_label = ctk.CTkLabel(
            self.left_frame,
            text="Rank: -"
        )
        self.rank_label.pack(pady=10)

        self.grade_label = ctk.CTkLabel(
            self.left_frame,
            text="Grade: -"
        )
        self.grade_label.pack()

        self.badge_label = ctk.CTkLabel(
            self.left_frame,
            text="Badge: None"
        )
        self.badge_label.pack(pady=5)

        # ======================
        # RIGHT SIDE
        # ======================

        self.progress_bar = ctk.CTkProgressBar(
            self.right_frame
        )

        self.progress_bar.pack(
            fill="x",
            padx=20,
            pady=15
        )

        self.text_label = ctk.CTkTextbox(
            self.right_frame,
            width=800,
            height=150
        )

        self.text_label.pack(
            fill="x",
            padx=20,
            pady=10
        )

        self.text_label.insert(
            "1.0",
            self.test_text
        )

        self.text_label.configure(
            state="disabled"
        )

        self.input_box = ctk.CTkTextbox(
            self.right_frame,
            width=800,
            height=180
        )

        self.input_box.pack(
            fill="x",
            padx=20,
            pady=10
        )

        self.input_box.bind(
            "<KeyRelease>",
            self.on_typing
        )

        self.stats_label = ctk.CTkLabel(
            self.right_frame,
            text="WPM: 0 | CPM: 0 | Accuracy: 0% | Errors: 0",
            font=("Arial",18)
        )

        self.stats_label.pack(
            pady=15
        )

    def start_timer(self, event):

        if not self.timer_running:

            self.start_time = time.time()

            self.timer_running = True

            self.update_timer()
    
    def update_timer(self):

        if not self.timer_running:
            return

        self.time_left -= 1

        self.timer_label.configure(
            text=f"Time Left: {self.time_left}s"
        )

        progress = self.time_left / self.test_duration

        self.progress_bar.set(progress)

        if self.time_left <= 0:

            self.timer_running = False

            self.finish_test()

            return

        self.after(1000, self.update_timer)

    def calculate_accuracy(self, original, typed):

        if len(typed) == 0:
            return 100
        
        correct = 0

        for i in range(
            min(len(original), len(typed))
        ):
            if original[i] == typed[i]:
                correct += 1
        
        accuracy = (
            correct / len(typed)
        ) * 100

        return round(accuracy, 2)


    def calculate_wpm(self, typed, elapsed):

        words = len(typed.split())
        minutes = elapsed / 60

        if minutes == 0:
            return 0

        return round(words / minutes, 2)

    def calculate_cpm(self, typed, elapsed):

        minutes = elapsed / 60

        if minutes == 0:
            return 0

        return round(len(typed) / minutes, 2)

    def count_errors(self, original, typed):

        errors = 0

        for i in range(
            min(len(original), len(typed))
        ):
            if original[i] != typed[i]:
                errors += 1

        return errors

    def finish_test(self):

        if self.start_time is None:
            return

        self.timer_running = False

        typed_text = self.input_box.get("1.0", "end").strip()

        elapsed = time.time() - self.start_time

        wpm = self.calculate_wpm(typed_text, elapsed)
        cpm = self.calculate_cpm(typed_text, elapsed)
        accuracy = self.calculate_accuracy(
            self.test_text,
            typed_text
        )
        errors = self.count_errors(
            self.test_text,
            typed_text
        )

        self.status_label.configure(
            text="Status: Finished"
        )

        self.stats_label.configure(
            text=f"WPM: {wpm} | CPM: {cpm} | Accuracy: {accuracy}% | Errors: {errors}"
        )
        rank = self.get_rank(wpm)

        self.rank_label.configure(
            text=f"Rank: {rank}"
        )

        score = self.calculate_score(
            wpm,
            accuracy
        )

        grade = self.get_grade(score)

        if self.live_accuracy == 100:
            badge = "Perfect Accuracy"

        elif self.live_wpm > 100:
            badge = "Speed Demon"

        elif self.live_errors == 0:
            badge = "No Mistakes"

        else:
            badge = "Keep Practicing"

        self.grade_label.configure(
            text=f"Grade: {grade}"
        )

        self.badge_label.configure(
            text=f"Badge: {badge}"
        )

        current_date = datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )

        self.db.save_result(
            current_date,
            self.live_wpm,
            self.live_cpm,
            self.live_accuracy,
            self.live_errors,
            score,
            rank,
            grade,
            badge,
            elapsed
        )

        self.update_summary()

    def restart_test(self):

        self.start_time = None

        self.timer_running = False

        self.time_left = self.test_duration

        self.timer_label.configure(
            text=f"Time Left: {self.time_left}s"
        )

        self.progress_bar.set(1)

        self.test_text = get_random_text()

        self.text_label.configure(state="normal")

        self.text_label.delete("1.0", "end")

        self.text_label.insert("1.0", self.test_text)

        self.text_label.configure(state="disabled")

        self.input_box.delete("1.0", "end")

        self.stats_label.configure(
            text="WPM: 0 | CPM: 0 | Accuracy: 0% | Errors: 0"
        )

        self.badge_label.configure(
            text="Badge: -"
        )

        self.rank_label.configure(
            text="Rank: -"
        )

        self.grade_label.configure(
            text="Grade: -"
        )
    
    def toggle_theme(self):

        if self.theme_switch.get():
            ctk.set_appearance_mode("dark")
        else:
            ctk.set_appearance_mode("light")
    
    def change_duration(self, value):

        self.test_duration = int(value)

        self.time_left = self.test_duration

        self.timer_label.configure(
            text=f"Time Left: {self.time_left}s"
        )

        self.progress_bar.set(1)
    
    def on_typing(self, event):
        if not self.timer_running:
            self.start_time = time.time()

            self.timer_running = True

            self.status_label.configure(
                text="Typing.."
            )

            self.update_timer()

            self.live_update()

        self.update_live_stats()

    def live_update(self):
        if not self.timer_running:
            return
        
        self.update_live_stats()

        self.after(self.update_interval, self.live_update)
    
    def update_live_stats(self):
        typed_text = self.input_box.get(
            "1.0",
            "end"
        ).strip()

        elapsed = time.time() - self.start_time

        if elapsed <= 0:
            return
        
        self.live_wpm = self.calculate_wpm(
            typed_text,
            elapsed
        )

        self.live_cpm = self.calculate_cpm(
            typed_text,
            elapsed
        )

        self.live_accuracy = self.calculate_accuracy(
            self.test_text,
            typed_text
        )

        self.live_errors = self.count_errors(
            self.test_text,
            typed_text
        )

        self.stats_label.configure(
            text=
            f"WPM: {self.live_wpm} |" 
            f"CPM: {self.live_cpm} |" 
            f"Accuracy: {self.live_accuracy}% |" 
            f"Errors: {self.live_errors}"
        )

        self.char_label.configure(
            text=
            f"Characters: {len(typed_text)} / {len(self.test_text)}"
        )

        if typed_text == self.test_text:
            self.finish_test()

    def analyze_characters(self, original, typed):
        for i in range(
            min(len(original), len(typed))
        ):
            target_char = original[i]

            if target_char not in self.error_map:
                self.error_map[target_char] = {
                    "errors":0,
                    "total":0
                }

            self.error_map[target_char]["total"] += 1

            if original[i] != typed[i]:
                self.error_map[target_char]["errors"] +=1
        
        self.update_live_stats()

    def get_top_mistakes(self):

        results = []

        for char, data in self.error_map.items():

            if data["total"] == 0:
                continue

            percentage = (
                data["errors"] /
                data["total"]
            ) * 100

            results.append(
                (
                    char,
                    percentage,
                    data["errors"]
                )
            )

        results.sort(
            key=lambda x: x[1],
            reverse=True
        )

        return results[:5]

    def get_recommendation(self):

        top = self.get_top_mistakes()

        recommendation = []

        for char, percent, count in top:

            recommendation.append(
                f"Practice character '{char}'"
            )

        return recommendation
    
    def show_error_report(self):

        top = self.get_top_mistakes()

        text = "Top Mistakes\n\n"

        for char, percent, count in top:

            text += (
                f"{char} -> "
                f"{count} errors "
                f"({percent:.1f}%)\n"
            )

        text += "\nRecommendations:\n"

        for item in self.get_recommendation():
            text += f"• {item}\n"

        messagebox.showinfo(
            "Error Report",
            text
        )
    
    def get_rank(self, wpm):

        if wpm < 30:
            return "Beginner"

        elif wpm < 50:
            return "Intermediate"

        elif wpm < 80:
            return "Advanced"

        elif wpm < 100:
            return "Expert"

        return "Master"

    def get_rank_color(self, rank):

        colors = {
            "Beginner": "gray",
            "Intermediate": "blue",
            "Advanced": "green",
            "Expert": "orange",
            "Master": "gold"
        }

        return colors.get(rank, "white")
    
    def calculate_score(
        self,
        wpm,
        accuracy
    ):

        return round(
            (wpm * 0.7)
            +
            (accuracy * 0.3)
        )
    
    def get_grade(self, score):

        if score >= 95:
            return "S"

        elif score >= 85:
            return "A"

        elif score >= 70:
            return "B"

        elif score >= 55:
            return "C"

        return "D"
    
    def update_summary(self):
        stats = self.db.get_statistics()

        if not stats:
            return

        total = stats[0] or 0
        best_wpm = stats[1] or 0
        best_acc = stats[2] or 0

        self.summary_label.configure(
            text=
            f"Tests: {total} | "
            f"Best WPM: {best_wpm} | "
            f"Best Accuracy: {best_acc}%"
        )

    def open_history(self):
        HistoryWindow(
            self,
            self.db
        )
    
    def clear_history(self):
        self.db.clear_history()
        self.update_summary()
    
    def open_dashboard(self):
        DashboardWindow(
            self,
            self.db
        )

