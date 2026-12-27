import argparse
import json
import sqlite3
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox

from docx import Document
from PyPDF2 import PdfReader


PROJECT_DIR = Path(__file__).parent


def read_document(filepath):
    filepath = Path(filepath)
    suffix = filepath.suffix.lower()
    if suffix == ".txt":
        return filepath.read_text(encoding="utf-8-sig")
    if suffix == ".docx":
        document = Document(filepath)
        return "\n".join(paragraph.text for paragraph in document.paragraphs)
    if suffix == ".pdf":
        with filepath.open("rb") as file:
            pdf = PdfReader(file)
            if pdf.is_encrypted:
                raise ValueError("Password-protected PDF is not supported.")
            return "\n".join(page.extract_text() or "" for page in pdf.pages)
    raise ValueError("Please select a TXT, DOCX or PDF file.")


def open_database(filepath):
    conn = sqlite3.connect(filepath)
    conn.execute(
        "CREATE TABLE IF NOT EXISTS words ("
        "id INTEGER PRIMARY KEY, word TEXT NOT NULL, "
        "normalized TEXT NOT NULL UNIQUE)"
    )
    conn.commit()
    return conn


def save_words(conn, words):
    added = 0
    with conn:
        for word in words:
            word = word.strip()
            if word:
                result = conn.execute(
                    "INSERT OR IGNORE INTO words (word, normalized) VALUES (?, ?)",
                    (word, word.casefold())
                )
                added += result.rowcount
    return added


def list_words(conn):
    return [row[0] for row in conn.execute("SELECT word FROM words ORDER BY id")]


class TextReader:
    def __init__(self, root, database=PROJECT_DIR / "words.db"):
        self.root = root
        self.conn = open_database(database)
        root.title("Text Reader")
        root.geometry("730x740")
        root.columnconfigure(1, weight=1)
        root.rowconfigure(0, weight=1)
        root.protocol("WM_DELETE_WINDOW", self.close)

        self.text_widget = tk.Text(root, bg="white", wrap="word")
        self.text_widget.grid(row=0, column=0, columnspan=2, padx=8, pady=8, sticky="nsew")
        scrollbar = tk.Scrollbar(root, command=self.text_widget.yview)
        scrollbar.grid(row=0, column=2, sticky="ns")
        self.text_widget.config(yscrollcommand=scrollbar.set)
        self.text_widget.tag_config("highlight", background="yellow")

        tk.Button(root, text="Open", command=self.open_file).grid(row=1, column=0, pady=5)
        self.filename = tk.StringVar(value="Select a TXT, DOCX or PDF file")
        tk.Label(root, textvariable=self.filename, anchor="w").grid(
            row=1, column=1, columnspan=2, sticky="ew"
        )

        self.word_entries = []
        for i in range(5):
            tk.Label(root, text=f"Word {i + 1}:").grid(row=i + 2, column=0, padx=5, pady=3)
            entry = tk.Entry(root)
            entry.grid(row=i + 2, column=1, padx=5, pady=3, sticky="ew")
            self.word_entries.append(entry)

        tk.Label(root, text="Search:").grid(row=7, column=0, padx=5, pady=5)
        self.search_entry = tk.Entry(root)
        self.search_entry.grid(row=7, column=1, padx=5, pady=5, sticky="ew")
        self.search_entry.bind("<Return>", self.search)
        self.search_button = tk.Button(root, text="Search", command=self.search)
        self.search_button.grid(row=7, column=2, padx=5, pady=5)

        tk.Button(root, text="Print Words", command=self.print_words).grid(
            row=8, column=0, padx=5, pady=5
        )
        self.add_word_button = tk.Button(
            root, text="Save Words", command=self.add_word_to_database
        )
        self.add_word_button.grid(row=8, column=1, padx=5, pady=5, sticky="w")
        self.status = tk.StringVar(value=f"Saved words: {len(list_words(self.conn))}")
        tk.Label(root, textvariable=self.status, anchor="w").grid(
            row=9, column=0, columnspan=3, sticky="ew", padx=8, pady=6
        )

    def load_file(self, filepath):
        text = read_document(filepath)
        self.text_widget.delete("1.0", "end")
        self.text_widget.insert("1.0", text)
        self.filename.set(Path(filepath).name)
        self.status.set(f"Loaded {len(text)} characters" if text.strip()
                        else "No extractable text found.")
        return text

    def open_file(self):
        filepath = filedialog.askopenfilename(filetypes=[
            ("Supported documents", "*.txt *.docx *.pdf"),
            ("Word documents", "*.docx"), ("PDF files", "*.pdf"),
            ("Text files", "*.txt")
        ])
        if not filepath:
            return
        try:
            self.load_file(filepath)
        except Exception as error:
            messagebox.showerror("Open error", str(error))

    def search(self, event=None):
        word = self.search_entry.get()
        self.text_widget.tag_remove("highlight", "1.0", "end")
        matches = 0
        if word:
            start_index = "1.0"
            count = tk.IntVar(master=self.root)
            while True:
                index = self.text_widget.search(
                    word, start_index, nocase=True, exact=True, count=count,
                    stopindex="end-1c"
                )
                if not index or count.get() <= 0:
                    break
                end_index = f"{index}+{count.get()}c"
                self.text_widget.tag_add("highlight", index, end_index)
                start_index = end_index
                matches += 1
        self.status.set(f"Matches: {matches}")
        return matches

    def print_words(self):
        words = [entry.get().strip() for entry in self.word_entries if entry.get().strip()]
        print(words)
        self.status.set(f"Entered words: {len(words)}")
        return words

    def add_word_to_database(self):
        words = self.print_words()
        try:
            added = save_words(self.conn, words)
            self.status.set(f"Added {added}. Saved words: {len(list_words(self.conn))}")
            return added
        except sqlite3.Error as error:
            messagebox.showerror("Database error", str(error))
            return 0

    def close(self):
        self.conn.close()
        self.root.destroy()


def run_check():
    from demo_data import create_demo_files

    out = PROJECT_DIR / "outputs"
    out.mkdir(exist_ok=True)
    files = create_demo_files(out)
    root = tk.Tk()
    app = TextReader(root, out / "words_demo.db")
    report = {}
    errors = []

    def check():
        try:
            for filepath in files:
                app.load_file(filepath)
                app.search_entry.delete(0, "end")
                app.search_entry.insert(0, "python")
                report[filepath.suffix] = app.search()
            for entry, word in zip(app.word_entries, ["Python", "SQL", "python", "O'Reilly", ""]):
                entry.insert(0, word)
            app.add_word_button.invoke()
            report["saved_words"] = list_words(app.conn)
        except Exception as error:
            errors.append(error)
        finally:
            app.close()

    root.after(100, check)
    root.mainloop()
    if errors:
        raise errors[0]
    if [report[ext] for ext in (".txt", ".docx", ".pdf")] != [2, 2, 2]:
        raise RuntimeError(f"Unexpected document matches: {report}")
    if report["saved_words"] != ["Python", "SQL", "O'Reilly"]:
        raise RuntimeError(f"Unexpected saved words: {report}")
    (out / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.check:
        run_check()
    else:
        root = tk.Tk()
        TextReader(root)
        root.mainloop()
