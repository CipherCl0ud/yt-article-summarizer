import customtkinter as ctk
from tkinter import messagebox
from tkinter.scrolledtext import ScrolledText

from summarizer import summarize_input


ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class SummarizerApp:
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("AI Article & Text Summarizer")
        self.root.geometry("1100x650")
        self.root.minsize(900, 550)

        # State
        self.mode = ctk.StringVar(value="auto")  # auto / url / text

        self.build_layout()

    # ---------- LAYOUT ----------

    def build_layout(self):
        # Root grid: sidebar (col 0) and main (col 1)
        self.root.grid_columnconfigure(0, weight=0)
        self.root.grid_columnconfigure(1, weight=1)
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_rowconfigure(1, weight=0)

        self.build_sidebar()
        self.build_main_panel()
        self.build_status_bar()

    def build_sidebar(self):
        sidebar = ctk.CTkFrame(self.root, width=220, corner_radius=0)
        sidebar.grid(row=0, column=0, rowspan=2, sticky="nsw")

        title = ctk.CTkLabel(
            sidebar,
            text="Summarizer",
            font=ctk.CTkFont(size=22, weight="bold"),
        )
        title.pack(pady=(20, 5), padx=15, anchor="w")

        subtitle = ctk.CTkLabel(
            sidebar,
            text="AI‑powered summary for\narticles & long text.",
            justify="left",
        )
        subtitle.pack(pady=(0, 20), padx=15, anchor="w")

        # Mode selector
        mode_label = ctk.CTkLabel(sidebar, text="Input mode:")
        mode_label.pack(pady=(10, 5), padx=15, anchor="w")

        mode_auto = ctk.CTkRadioButton(
            sidebar, text="Auto detect (URL or text)", variable=self.mode, value="auto"
        )
        mode_url = ctk.CTkRadioButton(
            sidebar, text="Article URL only", variable=self.mode, value="url"
        )
        mode_text = ctk.CTkRadioButton(
            sidebar, text="Plain text / transcript", variable=self.mode, value="text"
        )

        mode_auto.pack(pady=2, padx=20, anchor="w")
        mode_url.pack(pady=2, padx=20, anchor="w")
        mode_text.pack(pady=2, padx=20, anchor="w")

        # Presets / tips
        tips_label = ctk.CTkLabel(
            sidebar,
            text="\nTips:\n• Paste article link\n• Or paste YouTube transcript\n• Keep input under ~4000 chars",
            justify="left",
        )
        tips_label.pack(pady=(20, 10), padx=15, anchor="w")

        # About
        about_label = ctk.CTkLabel(
            sidebar,
            text="Built with:\n• CustomTkinter (GUI)\n• transformers (AI model)\n• newspaper3k (articles)",
            justify="left",
            font=ctk.CTkFont(size=11),
        )
        about_label.pack(pady=(10, 10), padx=15, anchor="w")

    def build_main_panel(self):
        main = ctk.CTkFrame(self.root, corner_radius=0)
        main.grid(row=0, column=1, sticky="nsew", padx=(0, 0), pady=(0, 0))

        main.grid_rowconfigure(1, weight=1)
        main.grid_columnconfigure(0, weight=1)

        # Toolbar
        toolbar = ctk.CTkFrame(main)
        toolbar.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        toolbar.grid_columnconfigure(0, weight=1)

        title = ctk.CTkLabel(
            toolbar,
            text="YouTube Transcript / Article / Text Summarizer",
            font=ctk.CTkFont(size=18, weight="bold"),
        )
        title.grid(row=0, column=0, sticky="w")

        summarize_btn = ctk.CTkButton(toolbar, text="Summarize", command=self.on_summarize_clicked)
        summarize_btn.grid(row=0, column=1, padx=(10, 0))

        clear_btn = ctk.CTkButton(toolbar, text="Clear", command=self.on_clear_clicked)
        clear_btn.grid(row=0, column=2, padx=(10, 0))

        copy_btn = ctk.CTkButton(toolbar, text="Copy Summary", command=self.on_copy_summary_clicked)
        copy_btn.grid(row=0, column=3, padx=(10, 0))

        # Split pane: input (top) and output (bottom)
        split = ctk.CTkFrame(main)
        split.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        split.grid_rowconfigure(0, weight=1)
        split.grid_rowconfigure(1, weight=1)
        split.grid_columnconfigure(0, weight=1)

        # Input panel
        input_frame = ctk.CTkFrame(split)
        input_frame.grid(row=0, column=0, sticky="nsew", pady=(0, 5))

        input_header = ctk.CTkFrame(input_frame)
        input_header.pack(fill="x", padx=5, pady=(5, 0))

        input_label = ctk.CTkLabel(input_header, text="Input")
        input_label.pack(side="left")

        self.input_count_label = ctk.CTkLabel(input_header, text="0 chars")
        self.input_count_label.pack(side="right")

        self.input_text = ScrolledText(
            input_frame,
            height=10,
            wrap="word",
            font=("Consolas", 11),
        )
        self.input_text.pack(fill="both", expand=True, padx=5, pady=5)
        self.input_text.bind("<<Modified>>", self.on_input_modified)

        # Output panel
        output_frame = ctk.CTkFrame(split)
        output_frame.grid(row=1, column=0, sticky="nsew", pady=(5, 0))

        output_header = ctk.CTkFrame(output_frame)
        output_header.pack(fill="x", padx=5, pady=(5, 0))

        output_label = ctk.CTkLabel(output_header, text="Summary")
        output_label.pack(side="left")

        self.output_count_label = ctk.CTkLabel(output_header, text="0 chars")
        self.output_count_label.pack(side="right")

        self.output_text = ScrolledText(
            output_frame,
            height=10,
            wrap="word",
            font=("Consolas", 11),
        )
        self.output_text.pack(fill="both", expand=True, padx=5, pady=5)

    def build_status_bar(self):
        status = ctk.CTkFrame(self.root, height=24, corner_radius=0)
        status.grid(row=1, column=1, sticky="ew")

        self.status_label = ctk.CTkLabel(status, text="Ready", anchor="w")
        self.status_label.pack(side="left", padx=10)

    # ---------- HELPERS ----------

    def set_status(self, text: str):
        self.status_label.configure(text=text)
        self.root.update_idletasks()

    def on_input_modified(self, event=None):
        # Reset modified flag
        self.input_text.edit_modified(False)
        content = self.input_text.get("1.0", "end")
        self.input_count_label.configure(text=f"{len(content.strip())} chars")

    def update_output_count(self):
        content = self.output_text.get("1.0", "end")
        self.output_count_label.configure(text=f"{len(content.strip())} chars")

    # ---------- BUTTON HANDLERS ----------

    def on_clear_clicked(self):
        self.input_text.delete("1.0", "end")
        self.output_text.delete("1.0", "end")
        self.input_count_label.configure(text="0 chars")
        self.output_count_label.configure(text="0 chars")
        self.set_status("Cleared")

    def on_copy_summary_clicked(self):
        summary = self.output_text.get("1.0", "end").strip()
        if not summary:
            messagebox.showinfo("Info", "There is no summary to copy.")
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(summary)
        self.set_status("Summary copied to clipboard")

    def on_summarize_clicked(self):
        user_input = self.input_text.get("1.0", "end").strip()
        if not user_input:
            messagebox.showwarning("Warning", "Please enter a URL or some text.")
            return

        # Adjust behavior based on selected mode
        mode = self.mode.get()
        if mode == "url" and not user_input.startswith(("http://", "https://")):
            messagebox.showwarning("Warning", "Mode is set to 'Article URL only', but input is not a URL.")
            return
        if mode == "text" and user_input.startswith(("http://", "https://")):
            messagebox.showwarning("Warning", "Mode is set to 'Text', but input looks like a URL.")
            return

        self.set_status("Summarizing... (first run may take a while to download the model)")

        try:
            source_type, summary = summarize_input(user_input)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to summarize:\n{e}")
            self.set_status("Error")
            return

        self.output_text.delete("1.0", "end")
        self.output_text.insert("1.0", summary)
        self.update_output_count()
        self.set_status(f"Done (source: {source_type})")

    # ---------- RUN ----------

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = SummarizerApp()
    app.run()
