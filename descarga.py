import os
import re

import requests
from bs4 import BeautifulSoup

CARPETA = "libros"
URL_TOP = "https://www.gutenberg.org/browse/scores/top"
HEADERS = {"User-Agent": "Mozilla/5.0 (proyecto escolar pyspark)"}

#limpiar el titulo al guardarlo
def limpiar_nombre(texto):
    texto = re.sub(r"\s*\(\d+\)\s*$", "", texto)
    texto = texto.split(" by ")[0]
    texto = re.sub(r"[^\w\- ]", "", texto)
    return re.sub(r"\s+", " ", texto).strip()[:80]

#con esto se descarga la pagina del top, se toma la primera lista que es la de los mas descragados de dai de ayer
def obtener_top():
    r = requests.get(URL_TOP, headers=HEADERS, timeout=30)
    r.raise_for_status()
    
    sopa = BeautifulSoup(r.text, "html.parser")
    
    # la primera lista es la de ayer
    lista = sopa.find("ol")
    
    libros = []
    
    for a in lista.find_all("a", href=re.compile(r"^/ebooks/\d+$")):
        id_libro = a["href"].split("/")[-1]
        libros.append((id_libro, limpiar_nombre(a.get_text())))
    return libros[:100]


def bajar_txt(id_libro):
    urls = [
        f"https://www.gutenberg.org/cache/epub/{id_libro}/pg{id_libro}.txt",
        f"https://www.gutenberg.org/ebooks/{id_libro}.txt.utf-8",
    ]
    for url in urls:
        try:
            r = requests.get(url, headers=HEADERS, timeout=60)
            if r.status_code == 200 and r.content:
                r.encoding = "utf-8"
                return r.text
        except requests.RequestException:
            pass
    return None

def descargar_libros(n):
    os.makedirs(CARPETA, exist_ok=True) #se crea la carpeta de libros si no existe
    for f in os.listdir(CARPETA): #se borra los libros de .txt que ya estaban
        if f.endswith(".txt"):
            os.remove(os.path.join(CARPETA, f))
    bajados = []
    for id_libro, titulo in obtener_top():
        if len(bajados) >= n:
            break
        texto = bajar_txt(id_libro)
        if texto is None:
            continue
        nombre = titulo or id_libro #se puede usar el id del libro para evitar nombres repetidos
        if nombre in bajados:
            nombre = f"{nombre} {id_libro}"
        with open(os.path.join(CARPETA, nombre + ".txt"), "w", encoding="utf-8") as f:
            f.write(texto) #guarda el archivo
        bajados.append(nombre)
    return bajados

