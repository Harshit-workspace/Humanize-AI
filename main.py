import threading
import csv
from pathlib import Path

import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox

from detector import AIDetector
from humanizer import humanize_text
from dataset_checker import check_dataset

from database import (
    initialize_database,
    save_analysis,
    get_history,    
    delete_history_item
)


# -----------------------------------------
# SETTINGS
# -----------------------------------------

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


# -----------------------------------------    
# MAIN APPLICATION
# -----------------------------------------

class HumanTextApp(ctk.CTk):

    def __init__(self):

        super().__init__()

        self.title("HumanText AI")
        self.geometry("1250x800")
        self.minsize(1000, 650)

        initialize_database()

        self.detector = AIDetector()

        self.history_data = []

        self.current_page = "Analytics Dashboard"

        self.configure(fg_color="#111827")

        self.create_layout()

        self.show_dashboard()


    # -----------------------------------------
    # LAYOUT
    # -----------------------------------------

    def create_layout(self):

        self.sidebar = ctk.CTkFrame(
            self,
            width=220,
            corner_radius=0,
            fg_color="#172033"
        )

        self.sidebar.pack(
            side="left",
            fill="y"
        )

        self.sidebar.pack_propagate(False)

        self.content = ctk.CTkFrame(
            self,
            corner_radius=0,
            fg_color="#111827"
        )

        self.content.pack(
            side="right",
            fill="both",
            expand=True
        )

        self.create_sidebar()


    # -----------------------------------------
    # SIDEBAR
    # -----------------------------------------

    def create_sidebar(self):

        ctk.CTkLabel(
            self.sidebar,
            text="HumanText AI",
            font=("Arial", 24, "bold"),
            text_color="#60A5FA"
        ).pack(
            padx=20,
            pady=(30, 10)
        )

        ctk.CTkLabel(
            self.sidebar,
            text="Writing Intelligence",
            font=("Arial", 12),
            text_color="#9CA3AF"
        ).pack(
            pady=(0, 30)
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
                height=45,
                anchor="w",
                fg_color="transparent",
                hover_color="#263449",
                text_color="#E5E7EB",
                font=("Arial", 14),
                command=command
            )

            button.pack(
                padx=15,
                pady=5,
                fill="x"
            )

            self.nav_buttons[name] = button

        ctk.CTkLabel(
            self.sidebar,
            text="Version 1.4",
            font=("Arial", 11),
            text_color="#6B7280"
        ).pack(
            side="bottom",
            pady=20
        )


    # -----------------------------------------
    # NAVIGATION
    # -----------------------------------------

    def update_navigation(self, active):

        for name, button in self.nav_buttons.items():

            if name == active:

                button.configure(
                    fg_color="#2563EB",
                    hover_color="#1D4ED8"
                )

            else:

                button.configure(
                    fg_color="transparent",
                    hover_color="#263449"
                )


    # -----------------------------------------
    # CLEAR CONTENT
    # -----------------------------------------

    def clear_content(self):

        for widget in self.content.winfo_children():
            widget.destroy()


    # -----------------------------------------
    # PAGE HEADER
    # -----------------------------------------

    def create_page_header(self, title, subtitle):

        header = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )

        header.pack(
            fill="x",
            padx=25,
            pady=(25, 10)
        )

        ctk.CTkLabel(
            header,
            text=title,
            font=("Arial", 28, "bold"),
            text_color="#F9FAFB"
        ).pack(
            anchor="w"
        )

        ctk.CTkLabel(
            header,
            text=subtitle,
            font=("Arial", 13),
            text_color="#9CA3AF"
        ).pack(
            anchor="w",
            pady=(5, 0)
        )


    # -----------------------------------------
    # CARD
    # -----------------------------------------

    def create_card(self, parent):

        return ctk.CTkFrame(
            parent,
            fg_color="#1F2937",
            corner_radius=15
        )


    # -----------------------------------------
    # DASHBOARD
    # -----------------------------------------

    def show_dashboard(self):

        self.clear_content()

        self.update_navigation("Analytics Dashboard")

        self.create_page_header(
            "Analytics Dashboard",
            "Overview of your writing analysis application."
        )

        container = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )

        container.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=20
        )

        stats = self.get_dashboard_stats()

        cards = [
            ("Total Analyses", stats["total"]),
            ("AI Analyses", stats["ai"]),
            ("Human Analyses", stats["human"]),
            ("Humanizer Uses", stats["humanizer"])
        ]

        for i, (name, value) in enumerate(cards):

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
                font=("Arial", 13),
                text_color="#9CA3AF"
            ).pack(
                pady=(20, 10)
            )

            ctk.CTkLabel(
                card,
                text=str(value),
                font=("Arial", 30, "bold"),
                text_color="#60A5FA"
            ).pack(
                pady=(0, 20)
            )

        info = self.create_card(container)

        info.grid(
            row=1,
            column=0,
            columnspan=4,
            sticky="ew",
            padx=10,
            pady=20
        )

        ctk.CTkLabel(
            info,
            text="Welcome to HumanText AI",
            font=("Arial", 20, "bold")
        ).pack(
            anchor="w",
            padx=20,
            pady=(20, 10)
        )

        ctk.CTkLabel(
            info,
            text=(
                "Analyze text, improve clarity, review previous "
                "activity and inspect your training dataset."
            ),
            font=("Arial", 14),
            text_color="#D1D5DB",
            wraplength=800
        ).pack(
            anchor="w",
            padx=20,
            pady=(0, 20)
        )


    # -----------------------------------------
    # DASHBOARD STATISTICS
    # -----------------------------------------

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


    # -----------------------------------------
    # AI DETECTOR
    # -----------------------------------------

    def show_detector(self):

        self.clear_content()

        self.update_navigation("AI Detector")

        self.create_page_header(
            "AI Detector",
            "Analyze text and view the model's prediction."
        )

        container = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )

        container.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=15
        )

        self.detector_input = ctk.CTkTextbox(
            container,
            height=250,
            font=("Arial", 14)
        )

        self.detector_input.pack(
            fill="x",
            pady=10
        )

        self.detector_input.insert(
            "1.0",
            ""
        )

        button_frame = ctk.CTkFrame(
            container,
            fg_color="transparent"
        )

        button_frame.pack(
            fill="x",
            pady=10
        )

        ctk.CTkButton(
            button_frame,
            text="Analyze Text",
            height=45,
            command=self.analyze_text
        ).pack(
            side="left",
            padx=(0, 10)
        )

        ctk.CTkButton(
            button_frame,
            text="Clear",
            height=45,
            fg_color="#374151",
            command=self.clear_detector
        ).pack(
            side="left"
        )

        self.detector_result = ctk.CTkFrame(
            container,
            fg_color="#1F2937",
            corner_radius=15
        )

        self.detector_result.pack(
            fill="x",
            pady=20
        )

        ctk.CTkLabel(
            self.detector_result,
            text="Results will appear here.",
            font=("Arial", 16),
            text_color="#9CA3AF"
        ).pack(
            padx=20,
            pady=30
        )


    def clear_detector(self):

        self.detector_input.delete(
            "1.0",
            "end"
        )

        for widget in self.detector_result.winfo_children():
            widget.destroy()

        ctk.CTkLabel(
            self.detector_result,
            text="Results will appear here.",
            font=("Arial", 16),
            text_color="#9CA3AF"
        ).pack(
            padx=20,
            pady=30
        )


    def analyze_text(self):

        text = self.detector_input.get(
            "1.0",
            "end"
        ).strip()

        if not text:

            messagebox.showwarning(
                "Empty Text",
                "Please enter some text first."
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

            for widget in self.detector_result.winfo_children():
                widget.destroy()

            percentage = round(
                float(ai_probability) * 100,
                1
            )

            ctk.CTkLabel(
                self.detector_result,
                text="Analysis Result",
                font=("Arial", 20, "bold")
            ).pack(
                pady=(20, 10)
            )

            ctk.CTkLabel(
                self.detector_result,
                text=str(prediction),
                font=("Arial", 25, "bold"),
                text_color="#60A5FA"
            ).pack(
                pady=10
            )

            ctk.CTkLabel(
                self.detector_result,
                text=f"Model score: {percentage}%",
                font=("Arial", 18)
            ).pack(
                pady=10
            )

            ctk.CTkLabel(
                self.detector_result,
                text=(
                    "This is a model prediction, not proof of "
                    "who wrote the text."
                ),
                font=("Arial", 12),
                text_color="#9CA3AF",
                wraplength=700
            ).pack(
                pady=(10, 20)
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


    # -----------------------------------------
    # HUMANIZER
    # -----------------------------------------

    def show_humanizer(self):

        self.clear_content()

        self.update_navigation("Humanizer")

        self.create_page_header(
            "Humanizer",
            "Improve clarity, flow and readability."
        )

        container = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )

        container.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=10
        )

        ctk.CTkLabel(
            container,
            text="Original Text",
            font=("Arial", 16, "bold")
        ).pack(
            anchor="w",
            pady=5
        )

        self.humanizer_input = ctk.CTkTextbox(
            container,
            height=220,
            font=("Arial", 14)
        )

        self.humanizer_input.pack(
            fill="x",
            pady=5
        )

        style_frame = ctk.CTkFrame(
            container,
            fg_color="transparent"
        )

        style_frame.pack(
            fill="x",
            pady=10
        )

        ctk.CTkLabel(
            style_frame,
            text="Writing Style:",
            font=("Arial", 13)
        ).pack(
            side="left",
            padx=10
        )

        self.humanizer_style = ctk.CTkOptionMenu(
            style_frame,
            values=[
                "Clear and natural",
                "Casual",
                "Academic",
                "Professional"
            ]
        )

        self.humanizer_style.pack(
            side="left",
            padx=10
        )

        self.humanizer_style.set(
            "Clear and natural"
        )

        self.humanizer_button = ctk.CTkButton(
            container,
            text="Improve Writing",
            height=45,
            command=self.start_humanizer
        )

        self.humanizer_button.pack(
            anchor="w",
            pady=10
        )

        ctk.CTkLabel(
            container,
            text="Improved Text",
            font=("Arial", 16, "bold")
        ).pack(
            anchor="w",
            pady=(15, 5)
        )

        self.humanizer_output = ctk.CTkTextbox(
            container,
            height=220,
            font=("Arial", 14)
        )

        self.humanizer_output.pack(
            fill="x",
            pady=5
        )

        button_frame = ctk.CTkFrame(
            container,
            fg_color="transparent"
        )

        button_frame.pack(
            fill="x",
            pady=10
        )

        ctk.CTkButton(
            button_frame,
            text="Copy Improved Text",
            command=self.copy_humanizer
        ).pack(
            side="left",
            padx=(0, 10)
        )

        ctk.CTkButton(
            button_frame,
            text="Clear All",
            fg_color="#374151",
            command=self.clear_humanizer
        ).pack(
            side="left"
        )

        self.humanizer_status = ctk.CTkLabel(
            container,
            text="",
            text_color="#9CA3AF"
        )

        self.humanizer_status.pack(
            anchor="w",
            pady=5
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

        thread = threading.Thread(
            target=self.humanizer_worker,
            args=(original, style),
            daemon=True
        )

        thread.start()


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


    # -----------------------------------------
    # HISTORY
    # -----------------------------------------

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

            if records:

                return records

        except Exception:

            pass

        return self.history_data


    def show_history(self):

        self.clear_content()

        self.update_navigation("History")

        self.create_page_header(
            "History",
            "Review your previous analyses."
        )

        container = ctk.CTkScrollableFrame(
            self.content,
            fg_color="transparent"
        )

        container.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=15
        )

        records = self.load_history()

        if not records:

            ctk.CTkLabel(
                container,
                text="No history available.",
                font=("Arial", 16),
                text_color="#9CA3AF"
            ).pack(
                pady=30
            )

            return

        for record in records:

            card = self.create_card(container)

            card.pack(
                fill="x",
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
                font=("Arial", 16, "bold"),
                text_color="#60A5FA"
            ).pack(
                anchor="w",
                padx=15,
                pady=(15, 5)
            )

            ctk.CTkLabel(
                card,
                text=f"Score: {score}",
                font=("Arial", 12),
                text_color="#9CA3AF"
            ).pack(
                anchor="w",
                padx=15,
                pady=5
            )

            ctk.CTkLabel(
                card,
                text=str(text)[:500],
                font=("Arial", 12),
                wraplength=850,
                justify="left"
            ).pack(
                anchor="w",
                padx=15,
                pady=(5, 15)
            )


    # -----------------------------------------
    # MODEL PERFORMANCE
    # -----------------------------------------

    def show_performance(self):

        self.clear_content()

        self.update_navigation("Model Performance")

        self.create_page_header(
            "Model Performance",
            "Inspect available model information."
        )

        container = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )

        container.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=15
        )

        card = self.create_card(container)

        card.pack(
            fill="x",
            pady=10
        )

        try:

            info = self.detector.get_model_info()

        except Exception as error:

            info = {
                "error": str(error)
            }

        for key, value in info.items():

            ctk.CTkLabel(
                card,
                text=f"{key}: {value}",
                font=("Arial", 14),
                text_color="#D1D5DB",
                wraplength=800
            ).pack(
                anchor="w",
                padx=20,
                pady=10
            )

        ctk.CTkLabel(
            container,
            text=(
                "Model statistics depend on the dataset and evaluation "
                "method. They do not establish the authorship of text."
            ),
            font=("Arial", 12),
            text_color="#9CA3AF",
            wraplength=800
        ).pack(
            anchor="w",
            pady=20
        )


    # -----------------------------------------
    # DATASET QUALITY
    # -----------------------------------------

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
            padx=25,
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
                font=("Arial", 13),
                text_color="#DC3545",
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
                font=("Arial", 12),
                text_color="#8492A6"
            ).pack(
                padx=15,
                pady=(16, 5)
            )

            ctk.CTkLabel(
                card,
                text=str(value),
                font=("Arial", 23, "bold"),
                text_color="#1769E0"
            ).pack(
                padx=15,
                pady=(0, 16)
            )

        ctk.CTkButton(
            container,
            text="Refresh Dataset",
            height=40,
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
            font=("Arial", 11),
            text_color="#8492A6",
            wraplength=750,
            justify="left"
        ).grid(
            row=4,
            column=0,
            columnspan=3,
            sticky="w",
            pady=5
        )


    # -----------------------------------------
    # RUN
    # -----------------------------------------


if __name__ == "__main__":

    app = HumanTextApp()

    app.mainloop()
