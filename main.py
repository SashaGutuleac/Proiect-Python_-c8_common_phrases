import os
import sys


def curata_fraza(fraza):
    fraza_mica = fraza.lower()
    caractere_curate = []

    for caracter in fraza_mica:
        if caracter.isalnum():
            caractere_curate.append(caracter)
        else:
            caractere_curate.append(" ")

    text_curat = "".join(caractere_curate)
    cuvinte = text_curat.split()
    return " ".join(cuvinte)


def extrage_fraze(text):
    text = text.replace("…", " ")
    text = text.replace("...", " ")

    separatori = [";", "?", "!"]
    for sep in separatori:
        text = text.replace(sep, ".")

    bucati = text.split(".")
    fraze = []

    for bucata in bucati:
        fraza_curata = curata_fraza(bucata)
        if fraza_curata != "":
            fraze.append(fraza_curata)

    return fraze


def extrage_fraze_unice(text):
    return set(extrage_fraze(text))


def citeste_fisier(cale_fisier):
    if not os.path.exists(cale_fisier):
        print(f"Eroare: fisierul '{cale_fisier}' nu exista.")
        return None

    if not os.path.isfile(cale_fisier):
        print(f"Eroare: '{cale_fisier}' nu este un fisier.")
        return None

    try:
        with open(cale_fisier, "r", encoding="utf-8") as fisier:
            return fisier.read()
    except UnicodeDecodeError:
        print(f"Eroare: fisierul '{cale_fisier}' nu a putut fi citit ca text UTF-8.")
        return None
    except OSError:
        print(f"Eroare: nu s-a putut deschide fisierul '{cale_fisier}'.")
        return None


def colecteaza_fisiere_din_lista(argumente):
    fisiere_rezultat = []

    for arg in argumente:
        cale = arg.strip().strip('"').strip("'")
        if cale == "":
            continue

        if os.path.isdir(cale):
            elemente = sorted(os.listdir(cale))
            for nume in elemente:
                if nume.lower().endswith(".txt"):
                    cale_completa = os.path.join(cale, nume)
                    fisiere_rezultat.append(cale_completa)
        else:
            fisiere_rezultat.append(cale)

    return fisiere_rezultat


def obtine_lista_fisiere():
    if len(sys.argv) > 1:
        return colecteaza_fisiere_din_lista(sys.argv[1:])

    print("Nu ai dat fisiere in linia de comanda.")
    print("Introdu calea unui folder cu fisiere .txt sau caile fisierelor separate prin virgula:")
    raspuns = input("> ").strip()

    if raspuns == "":
        return []

    parti = raspuns.split(",")
    return colecteaza_fisiere_din_lista(parti)


def gaseste_fraze_comune(lista_fisiere):
    aparitii_fraze = {}
    cai_vazute = set()
    fisiere_valide = 0

    for cale in lista_fisiere:
        cale_absoluta = os.path.abspath(cale)
        if cale_absoluta in cai_vazute:
            print(f"Atentie: fisierul '{cale}' a fost dat de mai multe ori si va fi ignorat.")
            continue
        cai_vazute.add(cale_absoluta)

        text = citeste_fisier(cale)
        if text is None:
            continue

        fisiere_valide = fisiere_valide + 1

        if text.strip() == "":
            print(f"Informatie: fisierul '{cale}' este gol.")
            continue

        fraze_fisier = extrage_fraze_unice(text)

        for fraza in fraze_fisier:
            if fraza not in aparitii_fraze:
                aparitii_fraze[fraza] = []
            aparitii_fraze[fraza].append(cale)

    if fisiere_valide < 2:
        print("Eroare: sunt necesare cel putin 2 fisiere valide pentru a gasi fraze comune.")
        return None

    fraze_comune = {}
    for fraza, fisiere in aparitii_fraze.items():
        if len(fisiere) >= 2:
            fraze_comune[fraza] = fisiere

    return fraze_comune


def gaseste_fraze_comune_cu_frecventa(lista_fisiere):
    aparitii_fisiere = {}
    total_aparitii = {}
    cai_vazute = set()
    fisiere_valide = 0

    for cale in lista_fisiere:
        cale_absoluta = os.path.abspath(cale)
        if cale_absoluta in cai_vazute:
            continue
        cai_vazute.add(cale_absoluta)

        text = citeste_fisier(cale)
        if text is None:
            continue

        fisiere_valide = fisiere_valide + 1

        if text.strip() == "":
            continue

        fraze_lista = extrage_fraze(text)
        fraze_unice = set(fraze_lista)
        nume_fisier = os.path.basename(cale)

        for fraza in fraze_lista:
            if fraza not in total_aparitii:
                total_aparitii[fraza] = 0
            total_aparitii[fraza] = total_aparitii[fraza] + 1

        for fraza in fraze_unice:
            if fraza not in aparitii_fisiere:
                aparitii_fisiere[fraza] = []
            aparitii_fisiere[fraza].append(nume_fisier)

    if fisiere_valide < 2:
        return None

    rezultate = []
    for fraza in sorted(aparitii_fisiere.keys()):
        fisiere = aparitii_fisiere[fraza]
        if len(fisiere) >= 2:
            rezultate.append({
                "fraza": fraza,
                "nr_fisiere": len(fisiere),
                "total_aparitii": total_aparitii[fraza],
                "fisiere": fisiere
            })

    return rezultate


def afiseaza_rezultate(fraze_comune):
    if fraze_comune is None:
        return

    if len(fraze_comune) == 0:
        print("Nu au fost gasite fraze comune.")
        return

    print(f"Fraze comune gasite ({len(fraze_comune)}):")

    fraze_sortate = sorted(fraze_comune.keys())
    numar = 1

    for fraza in fraze_sortate:
        fisiere = fraze_comune[fraza]
        lista_nume = ", ".join(fisiere)
        print(f'{numar}. "{fraza}" (in {len(fisiere)} fisiere: {lista_nume})')
        numar = numar + 1


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    lista_fisiere = obtine_lista_fisiere()

    if len(lista_fisiere) < 2:
        print("Eroare: trebuie sa introduci cel putin 2 fisiere .txt.")
        return

    fraze_comune = gaseste_fraze_comune(lista_fisiere)
    afiseaza_rezultate(fraze_comune)


if __name__ == "__main__":
    main()
