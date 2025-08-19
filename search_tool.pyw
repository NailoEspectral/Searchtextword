import tkinter as tk
from tkinter import filedialog, messagebox
import os, re, subprocess, sys

def browse():
    f = filedialog.askdirectory()
    if f:
        entry_folder.delete(0, tk.END)
        entry_folder.insert(0, f)

def search():
    listbox.delete(0, tk.END)
    keyword = entry_keyword.get().strip()
    folder = entry_folder.get().strip()
    filenames_only = var_filesonly.get()
    exact = var_exact.get()
    case_sensitive = var_case.get()

    if not keyword or not folder or not os.path.isdir(folder):
        messagebox.showwarning("Warning", "Enter a keyword and a valid folder.")
        return

    # Build pattern
    if exact:
        patt = r"\b" + re.escape(keyword) + r"\b"
    else:
        patt = re.escape(keyword)

    flags = 0 if case_sensitive else re.IGNORECASE

    # Walk folder
    count = 0
    for root, _, files in os.walk(folder):
        for name in files:
            if name.lower().endswith(".txt"):
                path = os.path.join(root, name)
                try:
                    hit_in_file = False
                    with open(path, "r", encoding="utf-8", errors="ignore") as f:
                        for line in f:
                            if re.search(patt, line, flags):
                                if filenames_only:
                                    listbox.insert(tk.END, path)
                                    count += 1
                                    hit_in_file = True
                                    break  # like /m: one per file
                                else:
                                    listbox.insert(tk.END, f"{path}: {line.strip()}")
                                    count += 1
                    # continue scanning files
                except Exception:
                    pass
    status.config(text=f"Results: {count}")

def open_selected(event=None):
    sel = listbox.get(tk.ACTIVE)
    if not sel:
        return
    path = sel.split(": ", 1)[0]
    if os.path.exists(path):
        if sys.platform.startswith("win"):
            os.startfile(path)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", path])
        else:
            subprocess.Popen(["xdg-open", path])

root = tk.Tk()
root.title("Text Search Tool")

tk.Label(root, text="Keyword:").grid(row=0, column=0, sticky="w", padx=6, pady=6)
entry_keyword = tk.Entry(root, width=40); entry_keyword.grid(row=0, column=1, padx=6, pady=6)

tk.Label(root, text="Folder:").grid(row=1, column=0, sticky="w", padx=6, pady=6)
entry_folder = tk.Entry(root, width=40); entry_folder.grid(row=1, column=1, padx=6, pady=6)
tk.Button(root, text="Browse", command=browse).grid(row=1, column=2, padx=6, pady=6)

var_filesonly = tk.BooleanVar(value=True)
tk.Checkbutton(root, text="Show filenames only", variable=var_filesonly).grid(row=2, column=1, sticky="w", padx=6)
var_exact = tk.BooleanVar(value=False)
tk.Checkbutton(root, text="Exact word", variable=var_exact).grid(row=2, column=1, sticky="e", padx=6)
var_case = tk.BooleanVar(value=False)
tk.Checkbutton(root, text="Case sensitive", variable=var_case).grid(row=2, column=2, sticky="w", padx=6)

tk.Button(root, text="Search", command=search).grid(row=3, column=1, pady=6)

listbox = tk.Listbox(root, width=90, height=18)
listbox.grid(row=4, column=0, columnspan=3, padx=6, pady=6, sticky="nsew")
listbox.bind("<Double-Button-1>", open_selected)

status = tk.Label(root, text="Ready"); status.grid(row=5, column=0, columnspan=3, sticky="w", padx=6, pady=4)

root.grid_columnconfigure(1, weight=1)
root.grid_rowconfigure(4, weight=1)
root.mainloop()
