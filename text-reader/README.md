# Text reader

Search TXT, DOCX and PDF documents and store words in SQLite.

The sample documents are created locally. I use them to check repeated matches and case-insensitive duplicates. The PDF reader works with selectable text.

## Run

Use Python 3.11 in a fresh environment. Run these commands from this folder.

~~~
python -m pip install -r requirements.txt
python run.py --check
python -m unittest -v
~~~

Run “python run.py” on a desktop with Tkinter to open the interface.
