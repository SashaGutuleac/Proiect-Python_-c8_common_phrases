import csv
import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from main import gaseste_fraze_comune_cu_frecventa


fisiere_selectate = []
ultimele_rezultate = []


def actualizeaza_lista_fisiere():
    lista_fisiere_ui.delete(0, tk.END)
    for cale in fisiere_selectate:
        lista_fisiere_ui.insert(tk.END, os.path.basename(cale))
    eticheta_fisiere.config(text=f"Fisiere selectate ({len(fisiere_selectate)}):")


def curata_tabel():
    for element in tabel.get_children():
        tabel.delete(element)


def selecteaza_fisiere():
    cai = filedialog.askopenfilenames(
        title="Selecteaza fisiere text",
        filetypes=[("Fisiere text", "*.txt"), ("Toate fisierele", "*.*")]
    )
    if not cai:
        return

    cai_existente = set()
    for cale in fisiere_selectate:
        cai_existente.add(os.path.abspath(cale))

    for cale in cai:
        cale_abs = os.path.abspath(cale)
        if cale_abs not in cai_existente:
            fisiere_selectate.append(cale)
            cai_existente.add(cale_abs)

    actualizeaza_lista_fisiere()
    eticheta_status.config(text="Fisiere adaugate. Apasa Analizeaza pentru rezultate.")


def sterge_lista():
    fisiere_selectate.clear()
    ultimele_rezultate.clear()
    actualizeaza_lista_fisiere()
    curata_tabel()
    eticheta_status.config(text="Lista a fost stearsa.")


def analizeaza_fisiere():
    if len(fisiere_selectate) < 2:
        messagebox.showwarning("Atentie", "Selecteaza cel putin 2 fisiere .txt.")
        return

    rezultate = gaseste_fraze_comune_cu_frecventa(fisiere_selectate)
    curata_tabel()
    ultimele_rezultate.clear()

    if rezultate is None:
        messagebox.showerror("Eroare", "Sunt necesare cel putin 2 fisiere valide.")
        return

    for item in rezultate:
        ultimele_rezultate.append(item)
        lista_nume = ", ".join(item["fisiere"])
        tabel.insert(
            "",
            tk.END,
            values=(item["fraza"], item["nr_fisiere"], item["total_aparitii"], lista_nume)
        )

    if len(rezultate) == 0:
        eticheta_status.config(text="Nu au fost gasite fraze comune.")
        messagebox.showinfo("Rezultat", "Nu au fost gasite fraze comune.")
    else:
        eticheta_status.config(text=f"Fraze comune gasite: {len(rezultate)}")


def exporta_csv():
    if len(ultimele_rezultate) == 0:
        messagebox.showwarning("Atentie", "Nu exista rezultate de exportat.")
        return

    cale = filedialog.asksaveasfilename(
        title="Salveaza rezultate CSV",
        defaultextension=".csv",
        filetypes=[("Fisiere CSV", "*.csv")]
    )
    if not cale:
        return

    try:
        with open(cale, "w", encoding="utf-8", newline="") as fisier:
            writer = csv.writer(fisier)
            writer.writerow(["Fraza", "Fisiere", "Total aparitii", "Lista fisiere"])
            for item in ultimele_rezultate:
                writer.writerow([
                    item["fraza"],
                    item["nr_fisiere"],
                    item["total_aparitii"],
                    ", ".join(item["fisiere"])
                ])
        messagebox.showinfo("Succes", "Rezultatele au fost salvate in fisierul CSV.")
    except OSError:
        messagebox.showerror("Eroare", "Nu s-a putut salva fisierul CSV.")


def exporta_txt():
    if len(ultimele_rezultate) == 0:
        messagebox.showwarning("Atentie", "Nu exista rezultate de exportat.")
        return

    cale = filedialog.asksaveasfilename(
        title="Salveaza rezultate TXT",
        defaultextension=".txt",
        filetypes=[("Fisiere text", "*.txt")]
    )
    if not cale:
        return

    try:
        with open(cale, "w", encoding="utf-8") as fisier:
            fisier.write(f"Fraze comune gasite ({len(ultimele_rezultate)}):\n")
            numar = 1
            for item in ultimele_rezultate:
                lista_nume = ", ".join(item["fisiere"])
                fisier.write(
                    f'{numar}. "{item["fraza"]}" '
                    f'(in {item["nr_fisiere"]} fisiere, total aparitii: {item["total_aparitii"]}: {lista_nume})\n'
                )
                numar = numar + 1
        messagebox.showinfo("Succes", "Rezultatele au fost salvate in fisierul TXT.")
    except OSError:
        messagebox.showerror("Eroare", "Nu s-a putut salva fisierul TXT.")


fereastra = tk.Tk()
fereastra.title("Common Phrases")
fereastra.geometry("860x540")
fereastra.minsize(700, 440)

frame_sus = ttk.Frame(fereastra, padding=12)
frame_sus.pack(fill=tk.X)

frame_butoane_sus = ttk.Frame(frame_sus)
frame_butoane_sus.pack(fill=tk.X)

buton_selecteaza = ttk.Button(frame_butoane_sus, text="Selecteaza fisiere", command=selecteaza_fisiere)
buton_selecteaza.pack(side=tk.LEFT, padx=(0, 8))

buton_sterge = ttk.Button(frame_butoane_sus, text="Sterge lista", command=sterge_lista)
buton_sterge.pack(side=tk.LEFT, padx=(0, 8))

buton_analizeaza = ttk.Button(frame_butoane_sus, text="Analizeaza", command=analizeaza_fisiere)
buton_analizeaza.pack(side=tk.RIGHT)

eticheta_fisiere = ttk.Label(frame_sus, text="Fisiere selectate (0):")
eticheta_fisiere.pack(anchor=tk.W, pady=(10, 4))

frame_lista = ttk.Frame(frame_sus)
frame_lista.pack(fill=tk.X)

scrollbar_lista = ttk.Scrollbar(frame_lista, orient=tk.VERTICAL)
lista_fisiere_ui = tk.Listbox(frame_lista, height=4, yscrollcommand=scrollbar_lista.set)
scrollbar_lista.config(command=lista_fisiere_ui.yview)

lista_fisiere_ui.pack(side=tk.LEFT, fill=tk.X, expand=True)
scrollbar_lista.pack(side=tk.RIGHT, fill=tk.Y)

frame_mijloc = ttk.Frame(fereastra, padding=(12, 0, 12, 12))
frame_mijloc.pack(fill=tk.BOTH, expand=True)

coloane = ("fraza", "fisiere", "total", "lista")
tabel = ttk.Treeview(frame_mijloc, columns=coloane, show="headings")

tabel.heading("fraza", text="Fraza")
tabel.heading("fisiere", text="Fisiere")
tabel.heading("total", text="Total aparitii")
tabel.heading("lista", text="Lista fisiere")

tabel.column("fraza", width=340, anchor=tk.W)
tabel.column("fisiere", width=80, anchor=tk.CENTER)
tabel.column("total", width=110, anchor=tk.CENTER)
tabel.column("lista", width=260, anchor=tk.W)

scrollbar_tabel = ttk.Scrollbar(frame_mijloc, orient=tk.VERTICAL, command=tabel.yview)
tabel.configure(yscrollcommand=scrollbar_tabel.set)

tabel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
scrollbar_tabel.pack(side=tk.RIGHT, fill=tk.Y)

frame_jos = ttk.Frame(fereastra, padding=(12, 0, 12, 12))
frame_jos.pack(fill=tk.X)

eticheta_status = ttk.Label(frame_jos, text="Selecteaza cel putin 2 fisiere .txt si apasa Analizeaza.")
eticheta_status.pack(side=tk.LEFT)

buton_txt = ttk.Button(frame_jos, text="Exporta TXT", command=exporta_txt)
buton_txt.pack(side=tk.RIGHT)

buton_csv = ttk.Button(frame_jos, text="Exporta CSV", command=exporta_csv)
buton_csv.pack(side=tk.RIGHT, padx=(0, 8))

fereastra.mainloop()
