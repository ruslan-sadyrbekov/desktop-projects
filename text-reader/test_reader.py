import sqlite3
import tempfile
import tkinter as tk
import unittest
from pathlib import Path
from unittest.mock import patch

from PyPDF2 import PdfWriter

from demo_data import create_demo_files
from run import TextReader, list_words, open_database, read_document, save_words


class ReaderChecks(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)

    def test_read_supported_files(self):
        for filepath in create_demo_files(self.folder):
            with self.subTest(file=filepath.suffix):
                text = read_document(filepath)
                self.assertEqual(text.lower().count("python"), 2)
                self.assertIn("SQL", text)
        txt = self.folder / "unicode.TXT"
        txt.write_text("Grüße, мир", encoding="utf-8-sig")
        self.assertEqual(read_document(txt), "Grüße, мир")

    def test_unsupported_and_invalid_files(self):
        invalid = self.folder / "bad.pdf"
        invalid.write_text("not a PDF", encoding="utf-8")
        with self.assertRaises(Exception):
            read_document(invalid)
        with self.assertRaises(ValueError):
            read_document(self.folder / "unknown.csv")
        with self.assertRaises(FileNotFoundError):
            read_document(self.folder / "missing.txt")
        encrypted = self.folder / "locked.pdf"
        writer = PdfWriter()
        writer.add_blank_page(width=100, height=100)
        writer.encrypt("demo")
        with encrypted.open("wb") as file:
            writer.write(file)
        with self.assertRaisesRegex(ValueError, "Password"):
            read_document(encrypted)

    def test_sqlite_roundtrip_and_duplicates(self):
        db = self.folder / "words.db"
        conn = open_database(db)
        try:
            self.assertEqual(save_words(conn, ["Python", "", " python ", "O'Reilly",
                                               "Straße", "STRASSE", "a'); DROP TABLE words; --"]), 4)
            self.assertEqual(save_words(conn, ["PYTHON"]), 0)
        finally:
            conn.close()
        conn = open_database(db)
        try:
            self.assertEqual(list_words(conn),
                             ["Python", "O'Reilly", "Straße", "a'); DROP TABLE words; --"])
            self.assertEqual(conn.execute("PRAGMA integrity_check").fetchone()[0], "ok")
        finally:
            conn.close()

    def create_app(self):
        root = tk.Tk()
        root.withdraw()
        app = TextReader(root, self.folder / "words.db")
        self.addCleanup(app.close)
        return app

    def test_gui_search_replace_and_cancel(self):
        app = self.create_app()
        files = create_demo_files(self.folder)
        app.load_file(files[0])
        app.search_entry.insert(0, "PYTHON")
        self.assertEqual(app.search(), 2)
        self.assertEqual(len(app.text_widget.tag_ranges("highlight")), 4)
        app.load_file(files[1])
        self.assertEqual(app.search(), 2)
        app.search_entry.delete(0, "end")
        app.search_entry.insert(0, ".")
        self.assertEqual(app.search(), 2)
        app.search_entry.delete(0, "end")
        self.assertEqual(app.search(), 0)
        self.assertEqual(app.text_widget.tag_ranges("highlight"), ())
        before = app.text_widget.get("1.0", "end-1c")
        with patch("run.filedialog.askopenfilename", return_value=""):
            app.open_file()
        self.assertEqual(app.text_widget.get("1.0", "end-1c"), before)
        with self.assertRaises(FileNotFoundError):
            app.load_file(self.folder / "missing.txt")
        self.assertEqual(app.text_widget.get("1.0", "end-1c"), before)

    def test_gui_save_all_nonempty_words(self):
        app = self.create_app()
        for entry, word in zip(app.word_entries, ["Python", "Sql", "PYTHON", "O'Reilly", ""]):
            entry.insert(0, word)
        self.assertEqual(int(app.add_word_button.invoke()), 3)
        self.assertEqual(int(app.add_word_button.invoke()), 0)
        self.assertEqual(list_words(app.conn), ["Python", "Sql", "O'Reilly"])


if __name__ == "__main__":
    unittest.main()
