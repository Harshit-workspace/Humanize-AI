import threading
import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox, filedialog
import csv

from detector import AIDetector
from humanizer import humanize_text
from dataset_checker import check_dataset

from database import (
    initialize_database,
    save_analysis,
    get_history,
    delete_history_item
)


# =========================================================
# CONFIGURATION
# =========================================================

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

BG = "#0B1120"
SIDEBAR = "#111827"
PANEL = "#172238"
CARD = "#1C2940"
BORDER = "#293852"
ACCENT = "#3B82F6"
ACCENT_HOVER = "#2563EB"
TEXT = "#F1F5F9"
MUTED = "#94A3B8"
GREEN = "#34D399"
RED = "#F87171"


# =========================================================
# MAIN APPLICATION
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
        self.history_data = []

        self.create_layout()
        self.show_dashboard()


    # =====================================================
    # LAYOUT
    # =====================================================

    def create_layout(self):

        self.sidebar = ctk.CTkFrame(
            self,
            width=245,
            corner_radius=0,
            fg_color=SIDEBAR
        )

        self.sidebar.pack(
            side="left",
            fill="y"
        )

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


    # =====================================================
    # SIDEBAR
    # =====================================================

    def create_sidebar(self):

        brand = ctk.CTkFrame(
            self.sidebar,
            fg_color="transparent"
        )

        brand.pack(
            fill="x",
            padx=20,
            pady=(30, 25)
        )

        ctk.CTkLabel(
            brand,
            text="HumanText AI",
            font=("Segoe UI", 25, "bold"),
            text_color="#60A5FA"
        ).pack(
            anchor="w"
        )

        ctk.CTkLabel(
            brand,
            text="WRITING INTELLIGENCE",
            font=("Segoe UI", 10, "bold"),
            text_color=MUTED
        ).pack(
            anchor="w",
            pady=(5, 0)
        )

        ctk.CTkFrame(
            self.sidebar,
            height=1,
            fg_color=BORDER
        ).pack(
            fill="x",
            padx=20,
            pady=10
        )

        ctk.CTkLabel(
            self.sidebar,
            text="WORKSPACE",
            font=("Segoe UI", 10, "bold"),
            text_color=MUTED
        ).pack(
            anchor="w",
            padx=25,
            pady=(15, 10)
        )

        navigation = [
            ("Analytics Dashboard", self.show_dashboard),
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

            button.pack(
                fill="x",
                padx=15,
                pady=4
            )

            self.nav_buttons[name] = button

        bottom = ctk.CTkFrame(
            self.sidebar,
            fg_color="transparent"
        )

        bottom.pack(
            side="bottom",
            fill="x",
            padx=20,
            pady=20
        )

        ctk.CTkFrame(
            bottom,
            height=1,
            fg_color=BORDER
        ).pack(
            fill="x",
            pady=(0, 15)
        )

        ctk.CTkLabel(
            bottom,
            text="HumanText AI",
            font=("Segoe UI", 12, "bold"),
            text_color=TEXT
        ).pack(
            anchor="w"
        )

        ctk.CTkLabel(
            bottom,
            text="Version 1.5",
            font=("Segoe UI", 11),
            text_color=MUTED
        ).pack(
            anchor="w",
            pady=(3, 0)
        )


    # =====================================================
    # NAVIGATION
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


    # =====================================================
    # CONTENT HELPERS
    # =====================================================

    def clear_content(self):

        for widget in self.content.winfo_children():
            widget.destroy()


    def create_page_header(self, title, subtitle):

        header = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )

        header.pack(
            fill="x",
            padx=35,
            pady=(30, 15)
        )

        ctk.CTkLabel(
            header,
            text=title,
            font=("Segoe UI", 30, "bold"),
            text_color=TEXT
        ).pack(
            anchor="w"
        )

        ctk.CTkLabel(
            header,
            text=subtitle,
            font=("Segoe UI", 13),
            text_color=MUTED
        ).pack(
            anchor="w",
            pady=(6, 0)
        )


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
            fg_color="transparent",
            scrollbar_button_color="#334155",
            scrollbar_button_hover_color="#475569"
        )

        container.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=10
        )

        return container


    # =====================================================
    # DASHBOARD
    # =====================================================

    def show_dashboard(self):

        self.clear_content()

        self.update_navigation("Analytics Dashboard")

        self.create_page_header(
            "Analytics Dashboard",
            "Overview of your writing analysis workspace."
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

            container.grid_columnconfigure(
                i,
                weight=1
            )

            ctk.CTkLabel(
                card,
                text=name,
                font=("Segoe UI", 13),
                text_color=MUTED
            ).pack(
                anchor="w",
                padx=20,
                pady=(20, 10)
            )

            ctk.CTkLabel(
                card,
                text=str(value),
                font=("Segoe UI", 32, "bold"),
                text_color=color
            ).pack(
                anchor="w",
                padx=20,
                pady=(0, 20)
            )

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
            text="Welcome to HumanText AI",
            font=("Segoe UI", 22, "bold"),
            text_color=TEXT
        ).pack(
            anchor="w",
            padx=25,
            pady=(25, 10)
        )

        ctk.CTkLabel(
            welcome,
            text=(
                "Analyze text, improve clarity, review activity and "
                "inspect your training dataset.\n\n"
                "Use the sidebar to access the different tools."
            ),
            font=("Segoe UI", 14),
            text_color=MUTED,
            justify="left"
        ).pack(
            anchor="w",
            padx=25,
            pady=(0, 25)
        )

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
            font=("Segoe UI", 18, "bold"),
            text_color=TEXT
        ).pack(
            anchor="w",
            padx=25,
            pady=(20, 15)
        )

        quick_buttons = ctk.CTkFrame(
            quick,
            fg_color="transparent"
        )

        quick_buttons.pack(
            fill="x",
            padx=20,
            pady=(0, 20)
        )

        ctk.CTkButton(
            quick_buttons,
            text="Open AI Detector",
            height=42,
            corner_radius=10,
            command=self.show_detector
        ).pack(
            side="left",
            padx=5
        )

        ctk.CTkButton(
            quick_buttons,
            text="Open Humanizer",
            height=42,
            corner_radius=10,
            command=self.show_humanizer
        ).pack(
            side="left",
            padx=5
        )

        ctk.CTkButton(
            quick_buttons,
            text="Dataset Quality",
            height=42,
            corner_radius=10,
            command=self.show_dataset_quality
        ).pack(
            side="left",
            padx=5
        )


    # =====================================================
    # DASHBOARD STATISTICS
    # =====================================================

    def get_dashboard_stats(self):

        records = self.load_history()

        total = len(records)
        ai = 0
        human = 0
        humanizer = 0

        for record in records:

            if isinstance(record, dict):

                label = str(
                    record.get("prediction", "")
                ).lower()

                if "ai" in label:
                    ai += 1

                elif "human" in label:
                    human += 1

                if record.get("improved_text"):
                    humanizer += 1

        return {
            "total": total,
            "ai": ai,
            "human": human,
            "humanizer": humanizer
        }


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

        input_card = self.create_card(container)

        input_card.pack(
            fill="x",
            padx=10,
            pady=10
        )

        ctk.CTkLabel(
            input_card,
            text="Text Input",
            font=("Segoe UI", 17, "bold"),
            text_color=TEXT
        ).pack(
            anchor="w",
            padx=20,
            pady=(20, 10)
        )

        self.detector_input = ctk.CTkTextbox(
            input_card,
            height=260,
            font=("Segoe UI", 14),
            corner_radius=10
        )

        self.detector_input.pack(
            fill="x",
            padx=20,
            pady=10
        )

        buttons = ctk.CTkFrame(
            input_card,
            fg_color="transparent"
        )

        buttons.pack(
            fill="x",
            padx=20,
            pady=(10, 20)
        )

        ctk.CTkButton(
            buttons,
            text="Analyze Text",
            height=44,
            corner_radius=10,
            command=self.analyze_text
        ).pack(
            side="left",
            padx=(0, 10)
        )

        ctk.CTkButton(
            buttons,
            text="Clear",
            height=44,
            corner_radius=10,
            fg_color="#334155",
            hover_color="#475569",
            command=self.clear_detector
        ).pack(
            side="left"
        )

        self.detector_result = self.create_card(container)

        self.detector_result.pack(
            fill="x",
            padx=10,
            pady=15
        )

        self.show_detector_placeholder()


    def show_detector_placeholder(self):

        for widget in self.detector_result.winfo_children():
            widget.destroy()

        ctk.CTkLabel(
            self.detector_result,
            text="Your analysis results will appear here.",
            font=("Segoe UI", 15),
            text_color=MUTED
        ).pack(
            padx=20,
            pady=30
        )


    def clear_detector(self):

        self.detector_input.delete(
            "1.0",
            "end"
        )

        self.show_detector_placeholder()


    def analyze_text(self):

        text = self.detector_input.get(
            "1.0",
            "end"
        ).strip()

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

            ai_probability, prediction = self.detector.predict(text)

            self.display_detector_result(
                prediction,
                ai_probability
            )

            percentage = round(
                float(ai_probability) * 100,
                1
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


    def display_detector_result(self, prediction, probability):

        for widget in self.detector_result.winfo_children():
            widget.destroy()

        percentage = round(
            float(probability) * 100,
            1
        )

        ctk.CTkLabel(
            self.detector_result,
            text="Analysis Result",
            font=("Segoe UI", 21, "bold"),
            text_color=TEXT
        ).pack(
            pady=(25, 10)
        )

        ctk.CTkLabel(
            self.detector_result,
            text=str(prediction),
            font=("Segoe UI", 28, "bold"),
            text_color=ACCENT
        ).pack(
            pady=10
        )

        ctk.CTkLabel(
            self.detector_result,
            text=f"Model score: {percentage}%",
            font=("Segoe UI", 18),
            text_color=TEXT
        ).pack(
            pady=10
        )

        ctk.CTkLabel(
            self.detector_result,
            text=(
                "This is a model prediction, not proof of authorship."
            ),
            font=("Segoe UI", 12),
            text_color=MUTED
        ).pack(
            pady=(10, 25)
        )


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

        input_card.pack(
            fill="x",
            padx=10,
            pady=10
        )

        ctk.CTkLabel(
            input_card,
            text="Original Text",
            font=("Segoe UI", 17, "bold"),
            text_color=TEXT
        ).pack(
            anchor="w",
            padx=20,
            pady=(20, 10)
        )

        self.humanizer_input = ctk.CTkTextbox(
            input_card,
            height=220,
            font=("Segoe UI", 14),
            corner_radius=10
        )

        self.humanizer_input.pack(
            fill="x",
            padx=20,
            pady=10
        )

        style_frame = ctk.CTkFrame(
            input_card,
            fg_color="transparent"
        )

        style_frame.pack(
            fill="x",
            padx=20,
            pady=10
        )

        ctk.CTkLabel(
            style_frame,
            text="Writing Style",
            font=("Segoe UI", 13, "bold"),
            text_color=TEXT
        ).pack(
            side="left",
            padx=(0, 15)
        )

        self.humanizer_style = ctk.CTkOptionMenu(
            style_frame,
            values=[
                "Clear and natural",
                "Casual",
                "Academic",
                "Professional"
            ],
            height=38
        )

        self.humanizer_style.pack(
            side="left"
        )

        self.humanizer_style.set(
            "Clear and natural"
        )

        self.humanizer_button = ctk.CTkButton(
            input_card,
            text="Improve Writing",
            height=45,
            corner_radius=10,
            command=self.start_humanizer
        )

        self.humanizer_button.pack(
            anchor="w",
            padx=20,
            pady=(10, 20)
        )

        output_card = self.create_card(container)

        output_card.pack(
            fill="x",
            padx=10,
            pady=15
        )

        ctk.CTkLabel(
            output_card,
            text="Improved Text",
            font=("Segoe UI", 17, "bold"),
            text_color=TEXT
        ).pack(
            anchor="w",
            padx=20,
            pady=(20, 10)
        )

        self.humanizer_output = ctk.CTkTextbox(
            output_card,
            height=220,
            font=("Segoe UI", 14),
            corner_radius=10
        )

        self.humanizer_output.pack(
            fill="x",
            padx=20,
            pady=10
        )

        buttons = ctk.CTkFrame(
            output_card,
            fg_color="transparent"
        )

        buttons.pack(
            fill="x",
            padx=20,
            pady=10
        )

        ctk.CTkButton(
            buttons,
            text="Copy Improved Text",
            height=40,
            corner_radius=10,
            command=self.copy_humanizer
        ).pack(
            side="left",
            padx=(0, 10)
        )

        ctk.CTkButton(
            buttons,
            text="Clear All",
            height=40,
            corner_radius=10,
            fg_color="#334155",
            hover_color="#475569",
            command=self.clear_humanizer
        ).pack(
            side="left"
        )

        self.humanizer_status = ctk.CTkLabel(
            output_card,
            text="",
            font=("Segoe UI", 12),
            text_color=MUTED
        )

        self.humanizer_status.pack(
            anchor="w",
            padx=20,
            pady=(0, 15)
        )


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
            text="Processing your text..."
        )

        threading.Thread(
            target=self.humanizer_worker,
            args=(original, style),
            daemon=True
        ).start()


    def humanizer_worker(self, original, style):

        try:

            result = humanize_text(
                original,
                style
            )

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
            text="An error occurred."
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

        self.humanizer_status.configure(
            text=""
        )


    # =====================================================
    # HISTORY
    # =====================================================

    def add_history(
        self,
        text,
        prediction,
        score,
        improved_text=""
    ):

        record = {
            "text": text,
            "prediction": prediction,
            "score": score,
            "improved_text": improved_text
        }

        self.history_data.append(record)

        try:

            save_analysis(
                text,
                prediction,
                score,
                improved_text
            )

        except Exception:

            pass


    def load_history(self):

        try:

            records = get_history()

            if records is not None:
                return records

        except Exception:

            pass

        return self.history_data


    def show_history(self):

        self.clear_content()

        self.update_navigation("History")

        self.create_page_header(
            "History",
            "Review your previous analysis activity."
        )

        container = self.create_scroll_container()

        records = self.load_history()

        if not records:

            ctk.CTkLabel(
                container,
                text="No history available.",
                font=("Segoe UI", 16),
                text_color=MUTED
            ).pack(
                pady=40
            )

            return

        for record in records:

            card = self.create_card(container)

            card.pack(
                fill="x",
                padx=10,
                pady=8
            )

            if isinstance(record, dict):

                text = record.get(
                    "text",
                    ""
                )

                prediction = record.get(
                    "prediction",
                    "Unknown"
                )

                score = record.get(
                    "score",
                    ""
                )

            else:

                text = str(record)
                prediction = "Unknown"
                score = ""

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
                text=f"Score: {score}",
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
                text_color=TEXT,
                wraplength=900,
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

        card.pack(
            fill="x",
            padx=10,
            pady=10
        )

        try:

            info = self.detector.get_model_info()

        except Exception as error:

            info = {
                "error": str(error)
            }

        for key, value in info.items():

            row = ctk.CTkFrame(
                card,
                fg_color="transparent"
            )

            row.pack(
                fill="x",
                padx=20,
                pady=10
            )

            ctk.CTkLabel(
                row,
                text=str(key),
                font=("Segoe UI", 14, "bold"),
                text_color=TEXT
            ).pack(
                side="left"
            )

            ctk.CTkLabel(
                row,
                text=str(value),
                font=("Segoe UI", 14),
                text_color=MUTED
            ).pack(
                side="right"
            )

        note = ctk.CTkLabel(
            container,
            text=(
                "Model statistics depend on the dataset and evaluation "
                "method. They do not establish the authorship of text."
            ),
            font=("Segoe UI", 12),
            text_color=MUTED,
            wraplength=850,
            justify="left"
        )

        note.pack(
            anchor="w",
            padx=15,
            pady=20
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

        container = getattr(
            self,
            "dataset_quality_container",
            None
        )

        if container is None:
            return

        for widget in container.winfo_children():
            widget.destroy()

        report = check_dataset()

        if "error" in report:

            ctk.CTkLabel(
                container,
                text=report["error"],
                font=("Segoe UI", 13),
                text_color=RED,
                wraplength=700
            ).pack(
                pady=20
            )

            return

        metrics = [
            ("Total Records", report["total_rows"]),
            ("Valid Records", report["valid_rows"]),
            ("Human Samples", report["human_count"]),
            ("AI Samples", report["ai_count"]),
            ("Dataset Balance", report["balance"]),
            ("Duplicate Texts", report["duplicates"]),
            ("Empty Texts", report["empty_texts"]),
            ("Missing Labels", report["missing_labels"]),
            ("Invalid Labels", report["invalid_labels"]),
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
            corner_radius=10,
            command=self.refresh_dataset_quality
        ).grid(
            row=3,
            column=0,
            columnspan=3,
            pady=18,
            sticky="w"
        )

        ctk.CTkLabel(
            container,
            text=(
                "These checks describe the CSV file; "
                "they do not measure detector accuracy."
            ),
            font=("Segoe UI", 11),
            text_color=MUTED,
            wraplength=750,
            justify="left"
        ).grid(
            row=4,
            column=0,
            columnspan=3,
            sticky="w",
            pady=5
        )


    # =====================================================
    # RUN APPLICATION
    # =====================================================


if __name__ == "__main__":

    app = HumanTextApp()

    app.mainloop()
