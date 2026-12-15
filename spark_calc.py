import json
import os
import string
import sys

CARPETA = "libros"
SALIDA = "salida"
VECTORES = os.path.join(SALIDA, "vectores")

def calcular():
    from pyspark.sql import SparkSession
    import nltk
    from nltk.corpus import stopwords

    os.environ["PYSPARK_PYTHON"] = sys.executable
    os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable

    try:
        palabras_vacias = set(stopwords.words("english"))
    except LookupError:
        nltk.download("stopwords", quiet=True)
        palabras_vacias = set(stopwords.words("english"))

    archivos = sorted(archivo for archivo in os.listdir(CARPETA) if archivo.endswith(".txt"))
    if len(archivos) < 2:
        raise ValueError("Descarga al menos 2 libros primero")
    
    textos = []
    for nombre_archivo in archivos:
        with open(os.path.join(CARPETA, nombre_archivo), encoding="utf-8", errors="ignore") as archivo:
            textos.append((nombre_archivo[:-4], archivo.read()))

    signos = string.punctuation + "“”‘’—–"
    tabla = {ord(c): None for c in signos}

    spark = (SparkSession.builder.master("local[4]").appName("gutenberg")
        .config("spark.ui.enabled", "false")
        .config("spark.driver.memory", "4g")
        .config("spark.python.worker.faulthandler.enabled", "true")
        .getOrCreate())
    sc = spark.sparkContext

    try:
        def contar(par):
            nombre, texto = par
            conteo = {}
            total = 0
            for palabra in texto.lower().split():
                palabra = palabra.translate(tabla)
                if palabra and palabra not in palabras_vacias:
                    conteo[palabra] = conteo.get(palabra, 0) + 1
                    total += 1
            return nombre, conteo, total
        
        documentos = sc.parallelize(textos, 4).map(contar).cache()
        total_libros = documentos.count()

        df = (documentos.flatMap(lambda d: [(p, 1) for p in d[1]])
            .reduceByKey(lambda a, b: a + b).collectAsMap())
        import math
        idf = sc.broadcast({p: math.log(total_libros / c) for p, c in df.items()})
 
        def calcular_peso(documento):
            nombre, conteo, total = documento
            pesos = {}
            for palabra, veces in conteo.items():
                valor = (veces / total) * idf.value[palabra]
                if valor > 0:
                    pesos[palabra] = valor
            norma = math.sqrt(sum(v * v for v in pesos.values())) or 1.0
            return nombre, {p: v / norma for p, v in pesos.items()}
        
        vectores = documentos.map(calcular_peso).cache()

        lista_vectores = vectores.collect()
        todos = sc.broadcast(lista_vectores)


        def comparar(libro):
            nombre, vector = libro
            similitudes = {}
            for otro, otro_vector in todos.value:
                similitudes[otro] = sum(v * otro_vector.get(p, 0.0) for p, v in vector.items())
            return nombre, similitudes
        
        filas = vectores.map(comparar).collect()
    finally:
        spark.stop()

    nombres = [n for n, _ in textos]
    posicion = {n: i for i, n in enumerate(nombres)}
    matriz = [[0.0] * len(nombres) for _ in nombres]
    for libro, similitudes in filas:
        for otro, valor in similitudes.items():
            matriz[posicion[libro]][posicion[otro]] = round(valor, 6)

    os.makedirs(VECTORES, exist_ok=True)
    for archivo in os.listdir(VECTORES):
        os.remove(os.path.join(VECTORES, archivo))
    for nombre, pesos in lista_vectores:
        with open(os.path.join(VECTORES, nombre + ".json"), "w", encoding="utf-8") as f:
            json.dump(pesos, f)
    with open(os.path.join(SALIDA, "matriz.json"), "w", encoding="utf-8") as f:
        json.dump({"libros": nombres, "matriz": matriz}, f)
        
    return len(nombres)