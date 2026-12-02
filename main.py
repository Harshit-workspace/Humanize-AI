
import threading
import re
import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox

from detector import AIDetector
from humanizer import humanize_text
from dataset_checker import check_dataset

from database import (
    initialize_database,
    save_analysis,
    get_history,
    register_user,
    authenticate_user,
)


# =========================================================
# SETTINGS
# =========================================================

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

BG = "#0B1120"
SIDEBAR = "#111827"
CARD = "#1C2940"
BORDER = "#293852"
ACCENT = "#3B82F6"
ACCENT_HOVER = "#2563EB"
TEXT = "#F1F5F9"
MUTED = "#94A3B8"
GREEN = "#34D399"
RED = "#F87171"


# =========================================================
# APPLICATION
# =========================================================

class HumanTextApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("HumanText AI")
        self.geometry("1280x820")
        self.minsize(1050, 700)
        self.configure(fg_color=BG)

        initialize_database()

        self.detector = AIDetector()
        self.current_user = None
        self.nav_buttons = {}

        self.show_login()

    # =====================================================
    # LOGIN
    # =====================================================

    def show_login(self):

        self.clear_window()

        frame = ctk.CTkFrame(self, fg_color=BG)
        frame.pack(fill="both", expand=True)

        card = ctk.CTkFrame(
            frame,
            fg_color=CARD,
            corner_radius=20,
            border_width=1,
            border_color=BORDER,
            width=430,
            height=510
        )
        card.place(relx=0.5, rely=0.5, anchor="center")
        card.pack_propagate(False)

        ctk.CTkLabel(
            card,
            text="HumanText AI",
            font=("Segoe UI", 30, "bold"),
            text_color=ACCENT
        ).pack(pady=(35, 5))

        ctk.CTkLabel(
            card,
            text="WRITING INTELLIGENCE",
            font=("Segoe UI", 12),
            text_color=MUTED
        ).pack(pady=(0, 25))

        ctk.CTkLabel(
            card,
            text="Login to your account",
            font=("Segoe UI", 19, "bold")
        ).pack(pady=10)

        self.login_username = ctk.CTkEntry(
            card,
            width=320,
            height=45,
            placeholder_text="Username or Email"
        )
        self.login_username.pack(pady=10)

        self.login_password = ctk.CTkEntry(
            card,
            width=320,
            height=45,
            placeholder_text="Password",
            show="*"
        )
        self.login_password.pack(pady=10)

        ctk.CTkButton(
            card,
            text="Login",
            width=320,
            height=45,
            command=self.login
        ).pack(pady=(20, 10))

        ctk.CTkButton(
            card,
            text="Create an Account",
            width=320,
            height=45,
            fg_color="#334155",
            hover_color="#475569",
            command=self.show_register
        ).pack(pady=10)

        ctk.CTkLabel(
            card,
            text="Version 1.8",
            font=("Segoe UI", 11),
            text_color=MUTED
        ).pack(pady=20)

        self.login_username.bind(
            "<Return>",
            lambda event: self.login()
        )
        self.login_password.bind(
            "<Return>",
            lambda event: self.login()
        )

    def login(self):

        username = self.login_username.get().strip()
        password = self.login_password.get()

        if not username or not password:
            messagebox.showwarning(
                "Missing Information",
                "Enter your username/email and password."
            )
            return

        try:
            success, user = authenticate_user(username, password)

            if success:
                self.current_user = user
                self.show_dashboard()
            else:
                messagebox.showerror(
                    "Login Failed",
                    "Incorrect username/email or password."
                )

        except Exception as error:
            messagebox.showerror(
                "Login Error",
                str(error)
            )

    # =====================================================
    # REGISTRATION
    # =====================================================

    def show_register(self):

        self.clear_window()

        frame = ctk.CTkFrame(self, fg_color=BG)
        frame.pack(fill="both", expand=True)

        card = ctk.CTkFrame(
            frame,
            fg_color=CARD,
            corner_radius=20,
            border_width=1,
            border_color=BORDER
        )
        card.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(
            card,
            text="Create Account",
            font=("Segoe UI", 27, "bold"),
            text_color=ACCENT
        ).pack(pady=(30, 20))

        self.reg_username = ctk.CTkEntry(
            card,
            width=350,
            height=45,
            placeholder_text="Username"
        )
        self.reg_username.pack(padx=30, pady=10)

        self.reg_email = ctk.CTkEntry(
            card,
            width=350,
            height=45,
            placeholder_text="Email"
        )
        self.reg_email.pack(padx=30, pady=10)

        self.reg_password = ctk.CTkEntry(
            card,
            width=350,
            height=45,
            placeholder_text="Password (minimum 8 characters)",
            show="*"
        )
        self.reg_password.pack(padx=30, pady=10)

        self.reg_confirm = ctk.CTkEntry(
            card,
            width=350,
            height=45,
            placeholder_text="Confirm Password",
            show="*"
        )
        self.reg_confirm.pack(padx=30, pady=10)

        ctk.CTkButton(
            card,
            text="Register",
            width=350,
            height=45,
            command=self.register
        ).pack(padx=30, pady=(20, 10))

        ctk.CTkButton(
            card,
            text="Back to Login",
            width=350,
            height=40,
            fg_color="#334155",
            hover_color="#475569",
            command=self.show_login
        ).pack(padx=30, pady=(5, 25))

    def register(self):

        username = self.reg_username.get().strip()
        email = self.reg_email.get().strip()
        password = self.reg_password.get()
        confirm = self.reg_confirm.get()

        if not username or not email or not password or not confirm:
            messagebox.showwarning(
                "Missing Information",
                "Please fill in all fields."
            )
            return

        if password != confirm:
            messagebox.showerror(
                "Password Error",
                "Passwords do not match."
            )
            return

        if len(password) < 8:
            messagebox.showerror(
                "Password Error",
                "Password must be at least 8 characters."
            )
            return

        try:
            success, message = register_user(
                username,
                email,
                password
            )

            if success:
                messagebox.showinfo(
                    "Success",
                    "Account created successfully. You can now log in."
                )
                self.show_login()
            else:
                messagebox.showerror(
                    "Registration Error",
                    message
                )

        except Exception as error:
            messagebox.showerror(
                "Registration Error",
                str(error)
            )

    # =====================================================
    # LOGOUT
    # =====================================================

    def logout(self):

        self.current_user = None
        self.show_login()

    # =====================================================
    # MAIN LAYOUT
    # =====================================================

    def show_dashboard(self):

        self.clear_window()

        self.sidebar = ctk.CTkFrame(
            self,
            width=245,
            corner_radius=0,
            fg_color=SIDEBAR
        )
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        self.content = ctk.CTkFrame(
            self,
            fg_color=BG,
            corner_radius=0
        )
        self.content.pack(
            side="right",
            fill="both",
            expand=True
        )

        self.create_sidebar()
        self.show_home()

    def create_sidebar(self):

        ctk.CTkLabel(
            self.sidebar,
            text="HumanText AI",
            font=("Segoe UI", 25, "bold"),
            text_color="#60A5FA"
        ).pack(padx=20, pady=(30, 5))

        ctk.CTkLabel(
            self.sidebar,
            text="WRITING INTELLIGENCE",
            font=("Segoe UI", 10, "bold"),
            text_color=MUTED
        ).pack(pady=(0, 25))

        ctk.CTkLabel(
            self.sidebar,
            text="WORKSPACE",
            font=("Segoe UI", 10, "bold"),
            text_color=MUTED
        ).pack(anchor="w", padx=25, pady=(10, 10))

        navigation = [
            ("Analytics Dashboard", self.show_home),
            ("AI Detector", self.show_detector),
            ("Humanizer", self.show_humanizer),
            ("History", self.show_history),
            ("Model Performance", self.show_performance),
            ("Dataset Quality", self.show_dataset_quality)
        ]

        self.nav_buttons = {}

        for name, command in navigation:

            button = ctk.CTkButton(
                self.sidebar,
                text=name,
                height=46,
                corner_radius=10,
                anchor="w",
                font=("Segoe UI", 13, "bold"),
                fg_color="transparent",
                hover_color="#24334B",
                text_color="#CBD5E1",
                command=command
            )
            button.pack(fill="x", padx=15, pady=4)
            self.nav_buttons[name] = button

        ctk.CTkFrame(
            self.sidebar,
            height=1,
            fg_color=BORDER
        ).pack(fill="x", padx=20, pady=15)

        username = self.current_user.get("username", "User")

        ctk.CTkLabel(
            self.sidebar,
            text=f"Logged in as: {username}",
            font=("Segoe UI", 12),
            text_color=TEXT,
            wraplength=200
        ).pack(anchor="w", padx=20, pady=5)

        ctk.CTkButton(
            self.sidebar,
            text="Log Out",
            height=40,
            fg_color="#334155",
            hover_color="#475569",
            command=self.logout
        ).pack(side="bottom", padx=15, pady=20, fill="x")

        ctk.CTkLabel(
            self.sidebar,
            text="Version 1.8",
            font=("Segoe UI", 11),
            text_color=MUTED
        ).pack(side="bottom", pady=(0, 5))

    # =====================================================
    # UI HELPERS
    # =====================================================

    def update_navigation(self, active):

        for name, button in self.nav_buttons.items():

            if name == active:
                button.configure(
                    fg_color=ACCENT,
                    hover_color=ACCENT_HOVER,
                    text_color="white"
                )
            else:
                button.configure(
                    fg_color="transparent",
                    hover_color="#24334B",
                    text_color="#CBD5E1"
                )

    def clear_content(self):

        for widget in self.content.winfo_children():
            widget.destroy()

    def clear_window(self):

        for widget in self.winfo_children():
            widget.destroy()

    def create_page_header(self, title, subtitle):

        header = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )
        header.pack(fill="x", padx=35, pady=(30, 15))

        ctk.CTkLabel(
            header,
            text=title,
            font=("Segoe UI", 30, "bold"),
            text_color=TEXT
        ).pack(anchor="w")

        ctk.CTkLabel(
            header,
            text=subtitle,
            font=("Segoe UI", 13),
            text_color=MUTED
        ).pack(anchor="w", pady=(6, 0))

    def create_card(self, parent):

        return ctk.CTkFrame(
            parent,
            fg_color=CARD,
            corner_radius=16,
            border_width=1,
            border_color=BORDER
        )

    def create_scroll_container(self):

        container = ctk.CTkScrollableFrame(
            self.content,
            fg_color="transparent"
        )
        container.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=10
        )
        return container

    # =====================================================
    # USER-SPECIFIC HISTORY
    # =====================================================

    def add_history(
        self,
        text,
        prediction,
        score,
        improved_text=""
    ):

        try:

            if not self.current_user:
                return

            user_id = self.current_user["id"]

            save_analysis(
                text,
                prediction,
                score,
                improved_text,
                user_id
            )

        except Exception as error:
            print("Database save error:", error)

    def load_history(self):

        try:

            if not self.current_user:
                return []

            user_id = self.current_user["id"]

            return get_history(user_id=user_id)

        except Exception as error:
            print("History error:", error)
            return []

    # =====================================================
    # DASHBOARD
    # =====================================================

    def get_dashboard_stats(self):

        records = self.load_history()

        total = len(records)
        ai = 0
        human = 0
        humanizer = 0

        for record in records:

            label = str(
                record.get("prediction", "")
            ).lower()

            if "humanizer" in label:
                humanizer += 1
            elif "ai" in label:
                ai += 1
            elif "human" in label:
                human += 1

            if record.get("improved_text") and "humanizer" not in label:
                humanizer += 1

        return {
            "total": total,
            "ai": ai,
            "human": human,
            "humanizer": humanizer
        }

    def show_home(self):

        self.clear_content()
        self.update_navigation("Analytics Dashboard")

        self.create_page_header(
            "Analytics Dashboard",
            "Your personal writing analysis overview."
        )

        container = self.create_scroll_container()
        stats = self.get_dashboard_stats()

        cards = [
            ("Total Analyses", stats["total"], ACCENT),
            ("AI Predictions", stats["ai"], RED),
            ("Human Predictions", stats["human"], GREEN),
            ("Humanizer Uses", stats["humanizer"], "#A78BFA")
        ]

        for i, (name, value, color) in enumerate(cards):

            card = self.create_card(container)
            card.grid(
                row=0,
                column=i,
                padx=10,
                pady=10,
                sticky="nsew"
            )

            container.grid_columnconfigure(i, weight=1)

            ctk.CTkLabel(
                card,
                text=name,
                font=("Segoe UI", 13),
                text_color=MUTED
            ).pack(anchor="w", padx=20, pady=(20, 10))

            ctk.CTkLabel(
                card,
                text=str(value),
                font=("Segoe UI", 32, "bold"),
                text_color=color
            ).pack(anchor="w", padx=20, pady=(0, 20))

        welcome = self.create_card(container)
        welcome.grid(
            row=1,
            column=0,
            columnspan=4,
            padx=10,
            pady=25,
            sticky="ew"
        )

        ctk.CTkLabel(
            welcome,
            text=f"Welcome, {self.current_user.get('username', 'User')}!",
            font=("Segoe UI", 22, "bold"),
            text_color=TEXT
        ).pack(anchor="w", padx=25, pady=(25, 10))

        ctk.CTkLabel(
            welcome,
            text=(
                "Analyze text, improve clarity, review your own "
                "activity and inspect your training dataset."
            ),
            font=("Segoe UI", 14),
            text_color=MUTED,
            wraplength=850
        ).pack(anchor="w", padx=25, pady=(0, 25))

        quick = self.create_card(container)
        quick.grid(
            row=2,
            column=0,
            columnspan=4,
            padx=10,
            pady=10,
            sticky="ew"
        )

        ctk.CTkLabel(
            quick,
            text="Quick Access",
            font=("Segoe UI", 18, "bold")
        ).pack(anchor="w", padx=25, pady=(20, 15))

        buttons = ctk.CTkFrame(
            quick,
            fg_color="transparent"
        )
        buttons.pack(fill="x", padx=20, pady=(0, 20))

        ctk.CTkButton(
            buttons,
            text="Open AI Detector",
            height=42,
            command=self.show_detector
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            buttons,
            text="Open Humanizer",
            height=42,
            command=self.show_humanizer
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            buttons,
            text="Dataset Quality",
            height=42,
            command=self.show_dataset_quality
        ).pack(side="left", padx=5)

    # =====================================================
    # AI DETECTOR
    # =====================================================

    def show_detector(self):

        self.clear_content()
        self.update_navigation("AI Detector")

        self.create_page_header(
            "AI Detector",
            "Analyze text and view the model's prediction."
        )

        container = self.create_scroll_container()
        card = self.create_card(container)
        card.pack(fill="x", padx=10, pady=10)

        self.detector_input = ctk.CTkTextbox(
            card,
            height=260,
            font=("Segoe UI", 14)
        )
        self.detector_input.pack(fill="x", padx=20, pady=20)

        buttons = ctk.CTkFrame(
            card,
            fg_color="transparent"
        )
        buttons.pack(fill="x", padx=20, pady=(0, 20))

        ctk.CTkButton(
            buttons,
            text="Analyze Text",
            height=44,
            command=self.analyze_text
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            buttons,
            text="Clear",
            height=44,
            fg_color="#334155",
            command=self.clear_detector
        ).pack(side="left")

        self.detector_result = self.create_card(container)
        self.detector_result.pack(fill="x", padx=10, pady=15)

        self.show_detector_placeholder()

    def show_detector_placeholder(self):

        for widget in self.detector_result.winfo_children():
            widget.destroy()

        ctk.CTkLabel(
            self.detector_result,
            text="Your analysis results will appear here.",
            font=("Segoe UI", 15),
            text_color=MUTED
        ).pack(padx=20, pady=30)

    def clear_detector(self):

        self.detector_input.delete("1.0", "end")
        self.show_detector_placeholder()

    def analyze_text(self):

        text = self.detector_input.get("1.0", "end").strip()

        if not text:
            messagebox.showwarning(
                "Empty Text",
                "Please enter text first."
            )
            return

        if len(text.split()) < 30:
            messagebox.showwarning(
                "Text Too Short",
                "Please enter at least 30 words."
            )
            return

        try:

            probability, prediction = self.detector.predict(text)

            percentage = round(float(probability) * 100, 1)

            self.display_detector_result(
                prediction,
                percentage
            )

            self.add_history(
                text,
                str(prediction),
                percentage
            )

        except Exception as error:
            messagebox.showerror(
                "Analysis Error",
                str(error)
            )

    def display_detector_result(self, prediction, percentage):

        for widget in self.detector_result.winfo_children():
            widget.destroy()

        ctk.CTkLabel(
            self.detector_result,
            text="Analysis Result",
            font=("Segoe UI", 21, "bold")
        ).pack(pady=(25, 10))

        ctk.CTkLabel(
            self.detector_result,
            text=str(prediction),
            font=("Segoe UI", 28, "bold"),
            text_color=ACCENT
        ).pack(pady=10)

        ctk.CTkLabel(
            self.detector_result,
            text=f"Model score: {percentage}%",
            font=("Segoe UI", 18)
        ).pack(pady=10)

        ctk.CTkLabel(
            self.detector_result,
            text="This is a model prediction, not proof of authorship.",
            font=("Segoe UI", 12),
            text_color=MUTED
        ).pack(pady=(10, 25))

    # =====================================================
    # HUMANIZER
    # =====================================================

    def show_humanizer(self):

        self.clear_content()
        self.update_navigation("Humanizer")

        self.create_page_header(
            "Humanizer",
            "Improve clarity, flow and readability."
        )

        container = self.create_scroll_container()

        input_card = self.create_card(container)
        input_card.pack(fill="x", padx=10, pady=10)

        ctk.CTkLabel(
            input_card,
            text="Original Text",
            font=("Segoe UI", 17, "bold")
        ).pack(anchor="w", padx=20, pady=(20, 10))

        self.humanizer_input = ctk.CTkTextbox(
            input_card,
            height=220,
            font=("Segoe UI", 14)
        )
        self.humanizer_input.pack(fill="x", padx=20, pady=10)
        self.humanizer_input.bind(
            "<KeyRelease>",
            self.update_humanizer_statistics
        )

        self.original_stats_label = ctk.CTkLabel(
            input_card,
            text="Words: 0   Characters: 0   Sentences: 0   Paragraphs: 0   Reading time: 0 min",
            font=("Segoe UI", 11),
            text_color=MUTED
        )
        self.original_stats_label.pack(
            anchor="w",
            padx=20,
            pady=(0, 12)
        )

        style_frame = ctk.CTkFrame(
            input_card,
            fg_color="transparent"
        )
        style_frame.pack(fill="x", padx=20, pady=10)

        ctk.CTkLabel(
            style_frame,
            text="Writing Style",
            font=("Segoe UI", 13, "bold")
        ).pack(side="left", padx=(0, 15))

        self.humanizer_style = ctk.CTkOptionMenu(
            style_frame,
            values=[
                "Clear and natural",
                "Casual",
                "Academic",
                "Professional"
            ]
        )
        self.humanizer_style.pack(side="left")
        self.humanizer_style.set("Clear and natural")

        self.humanizer_button = ctk.CTkButton(
            input_card,
            text="Improve Writing",
            height=45,
            command=self.start_humanizer
        )
        self.humanizer_button.pack(
            anchor="w",
            padx=20,
            pady=(10, 20)
        )

        output_card = self.create_card(container)
        output_card.pack(fill="x", padx=10, pady=15)

        ctk.CTkLabel(
            output_card,
            text="Improved Text",
            font=("Segoe UI", 17, "bold")
        ).pack(anchor="w", padx=20, pady=(20, 10))

        self.humanizer_output = ctk.CTkTextbox(
            output_card,
            height=220,
            font=("Segoe UI", 14)
        )
        self.humanizer_output.pack(fill="x", padx=20, pady=10)
        self.humanizer_output.bind(
            "<KeyRelease>",
            self.update_humanizer_statistics
        )

        self.improved_stats_label = ctk.CTkLabel(
            output_card,
            text="Words: 0   Characters: 0   Sentences: 0   Paragraphs: 0   Reading time: 0 min",
            font=("Segoe UI", 11),
            text_color=MUTED
        )
        self.improved_stats_label.pack(
            anchor="w",
            padx=20,
            pady=(0, 12)
        )

        self.comparison_label = ctk.CTkLabel(
            output_card,
            text="Word difference: 0",
            font=("Segoe UI", 12, "bold"),
            text_color=ACCENT
        )
        self.comparison_label.pack(
            anchor="w",
            padx=20,
            pady=(0, 8)
        )

        buttons = ctk.CTkFrame(
            output_card,
            fg_color="transparent"
        )
        buttons.pack(fill="x", padx=20, pady=10)

        ctk.CTkButton(
            buttons,
            text="Copy Improved Text",
            height=40,
            command=self.copy_humanizer
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            buttons,
            text="Clear All",
            height=40,
            fg_color="#334155",
            command=self.clear_humanizer
        ).pack(side="left")

        self.humanizer_status = ctk.CTkLabel(
            output_card,
            text="",
            text_color=MUTED
        )
        self.humanizer_status.pack(
            anchor="w",
            padx=20,
            pady=(0, 15)
        )

        self.update_humanizer_statistics()

    # =====================================================
    # LIVE WRITING STATISTICS
    # =====================================================

    def get_text_statistics(self, text):

        cleaned = text.strip()

        words = re.findall(
            r"\b[\w’'-]+\b",
            cleaned,
            flags=re.UNICODE
        )

        sentences = len(
            re.findall(r"[.!?]+(?:\s|$)", cleaned)
        )

        if cleaned and sentences == 0:
            sentences = 1

        paragraphs = len([
            paragraph
            for paragraph in re.split(r"\n\s*\n", cleaned)
            if paragraph.strip()
        ])

        word_count = len(words)

        # Estimated reading speed: 200 words per minute.
        reading_minutes = (
            max(1, (word_count + 199) // 200)
            if word_count else 0
        )

        return {
            "words": word_count,
            "characters": len(cleaned),
            "sentences": sentences,
            "paragraphs": paragraphs,
            "reading_minutes": reading_minutes
        }

    def format_statistics(self, stats):

        return (
            f"Words: {stats['words']}   "
            f"Characters: {stats['characters']}   "
            f"Sentences: {stats['sentences']}   "
            f"Paragraphs: {stats['paragraphs']}   "
            f"Reading time: {stats['reading_minutes']} min"
        )

    def update_humanizer_statistics(self, event=None):

        if not hasattr(self, "humanizer_input"):
            return

        original = self.humanizer_input.get(
            "1.0",
            "end"
        ).strip()

        improved = self.humanizer_output.get(
            "1.0",
            "end"
        ).strip()

        original_stats = self.get_text_statistics(original)
        improved_stats = self.get_text_statistics(improved)

        self.original_stats_label.configure(
            text=self.format_statistics(original_stats)
        )

        self.improved_stats_label.configure(
            text=self.format_statistics(improved_stats)
        )

        difference = (
            improved_stats["words"] - original_stats["words"]
        )

        if difference > 0:
            difference_text = (
                f"Word difference: +{difference} words"
            )
        elif difference < 0:
            difference_text = (
                f"Word difference: {difference} words"
            )
        else:
            difference_text = "Word difference: 0 words"

        self.comparison_label.configure(
            text=difference_text
        )

    # =====================================================
    # HUMANIZER PROCESSING
    # =====================================================

    def start_humanizer(self):

        original = self.humanizer_input.get(
            "1.0",
            "end"
        ).strip()

        if not original:
            messagebox.showwarning(
                "Empty Text",
                "Please enter text first."
            )
            return

        style = self.humanizer_style.get()

        self.humanizer_button.configure(
            state="disabled",
            text="Processing..."
        )

        self.humanizer_status.configure(
            text="Processing..."
        )

        threading.Thread(
            target=self.humanizer_worker,
            args=(original, style),
            daemon=True
        ).start()

    def humanizer_worker(self, original, style):

        try:

            result = humanize_text(original, style)

            self.after(
                0,
                lambda: self.show_humanizer_result(
                    result,
                    original
                )
            )

        except Exception as error:

            self.after(
                0,
                lambda: self.humanizer_error(str(error))
            )

    def show_humanizer_result(self, result, original):

        self.humanizer_output.delete(
            "1.0",
            "end"
        )

        self.humanizer_output.insert(
            "1.0",
            str(result)
        )

        self.update_humanizer_statistics()

        self.humanizer_button.configure(
            state="normal",
            text="Improve Writing"
        )

        self.humanizer_status.configure(
            text="Finished."
        )

        self.add_history(
            original,
            "Humanizer",
            0,
            str(result)
        )

    def humanizer_error(self, error):

        self.humanizer_button.configure(
            state="normal",
            text="Improve Writing"
        )

        self.humanizer_status.configure(
            text="Error occurred."
        )

        messagebox.showerror(
            "Humanizer Error",
            error
        )

    def copy_humanizer(self):

        text = self.humanizer_output.get(
            "1.0",
            "end"
        ).strip()

        if not text:
            messagebox.showwarning(
                "Nothing to Copy",
                "There is no improved text."
            )
            return

        self.clipboard_clear()
        self.clipboard_append(text)

        messagebox.showinfo(
            "Copied",
            "Text copied to clipboard."
        )

    def clear_humanizer(self):

        self.humanizer_input.delete(
            "1.0",
            "end"
        )

        self.humanizer_output.delete(
            "1.0",
            "end"
        )

        self.humanizer_status.configure(text="")

        self.update_humanizer_statistics()

    # =====================================================
    # HISTORY
    # =====================================================

    def show_history(self):

        self.clear_content()
        self.update_navigation("History")

        self.create_page_header(
            "My History",
            "Review only your own previous analysis activity."
        )

        container = self.create_scroll_container()
        records = self.load_history()

        if not records:

            ctk.CTkLabel(
                container,
                text="No personal history available yet.",
                font=("Segoe UI", 16),
                text_color=MUTED
            ).pack(pady=40)

            return

        for record in records:

            card = self.create_card(container)
            card.pack(fill="x", padx=10, pady=8)

            prediction = record.get(
                "prediction",
                "Unknown"
            )

            text = record.get("text", "")
            score = record.get("score", "")

            ctk.CTkLabel(
                card,
                text=str(prediction),
                font=("Segoe UI", 16, "bold"),
                text_color=ACCENT
            ).pack(
                anchor="w",
                padx=20,
                pady=(20, 5)
            )

            ctk.CTkLabel(
                card,
                text=f"Score: {score}%",
                font=("Segoe UI", 12),
                text_color=MUTED
            ).pack(
                anchor="w",
                padx=20,
                pady=5
            )

            ctk.CTkLabel(
                card,
                text=str(text)[:500],
                font=("Segoe UI", 13),
                wraplength=850,
                justify="left"
            ).pack(
                anchor="w",
                padx=20,
                pady=(5, 20)
            )

    # =====================================================
    # MODEL PERFORMANCE
    # =====================================================

    def show_performance(self):

        self.clear_content()
        self.update_navigation("Model Performance")

        self.create_page_header(
            "Model Performance",
            "Inspect available model information."
        )

        container = self.create_scroll_container()

        card = self.create_card(container)
        card.pack(fill="x", padx=10, pady=10)

        try:
            info = self.detector.get_model_info()
        except Exception as error:
            info = {"Information": str(error)}

        for key, value in info.items():

            ctk.CTkLabel(
                card,
                text=f"{key}: {value}",
                font=("Segoe UI", 14),
                text_color=TEXT,
                wraplength=800
            ).pack(
                anchor="w",
                padx=20,
                pady=10
            )

    # =====================================================
    # DATASET QUALITY
    # =====================================================

    def show_dataset_quality(self):

        self.clear_content()
        self.update_navigation("Dataset Quality")

        self.create_page_header(
            "Dataset Quality",
            "Inspect the quality and balance of your training dataset."
        )

        self.dataset_quality_container = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )

        self.dataset_quality_container.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=10
        )

        self.refresh_dataset_quality()

    def refresh_dataset_quality(self):

        container = self.dataset_quality_container

        for widget in container.winfo_children():
            widget.destroy()

        try:
            report = check_dataset()

        except Exception as error:

            ctk.CTkLabel(
                container,
                text=str(error),
                text_color=RED
            ).pack(pady=20)

            return

        if not report or "error" in report:

            ctk.CTkLabel(
                container,
                text=report.get(
                    "error",
                    "Could not read dataset."
                ),
                text_color=RED
            ).pack(pady=20)

            return

        metrics = [
            ("Total Records", report.get("total_rows", 0)),
            ("Valid Records", report.get("valid_rows", 0)),
            ("Human Samples", report.get("human_count", 0)),
            ("AI Samples", report.get("ai_count", 0)),
            ("Dataset Balance", report.get("balance", "Unknown")),
            ("Duplicate Texts", report.get("duplicates", 0)),
            ("Empty Texts", report.get("empty_texts", 0)),
            ("Missing Labels", report.get("missing_labels", 0)),
            ("Invalid Labels", report.get("invalid_labels", 0))
        ]

        for index, (name, value) in enumerate(metrics):

            card = self.create_card(container)

            card.grid(
                row=index // 3,
                column=index % 3,
                padx=8,
                pady=8,
                sticky="nsew"
            )

            container.grid_columnconfigure(
                index % 3,
                weight=1
            )

            ctk.CTkLabel(
                card,
                text=name,
                font=("Segoe UI", 12),
                text_color=MUTED
            ).pack(
                padx=15,
                pady=(16, 5)
            )

            ctk.CTkLabel(
                card,
                text=str(value),
                font=("Segoe UI", 23, "bold"),
                text_color=ACCENT
            ).pack(
                padx=15,
                pady=(0, 16)
            )

        ctk.CTkButton(
            container,
            text="Refresh Dataset",
            height=42,
            command=self.refresh_dataset_quality
        ).grid(
            row=3,
            column=0,
            columnspan=3,
            pady=18,
            sticky="w"
        )


# =========================================================
# RUN APPLICATION
# =========================================================

if __name__ == "__main__":

    app = HumanTextApp()
    app.mainloop()
