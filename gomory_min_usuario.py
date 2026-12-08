import numpy as np
from gomory_min_export import construir_tabla_inicial, simplex, aplicar_corte_gomory, exportar_excel, imprimir_tabla

# ------------------------------
# Entrada interactiva del usuario
# ------------------------------

def input_vector(prompt, length):
    while True:
        try:
            vals = input(prompt).strip().split()
            if len(vals) != length:
                print(f" Ingresa exactamente {length} valores separados por espacio.")
                continue
            return [float(v) for v in vals]
        except:
            print("Entrada inválida. Intenta de nuevo.")

def input_restriction(n_vars, idx):
    while True:
        try:
            coef = input_vector(f"Coeficientes de restricción #{idx+1} (separados por espacio): ", n_vars)
            signo = input("Tipo de restricción (<=, >=, =): ").strip()
            if signo not in ["<=", ">=", "="]:
                print("El signo debe ser <=, >= o =.")
                continue
            rhs = float(input("Lado derecho (valor numérico): "))
            return coef, signo, rhs
        except:
            print("Entrada inválida. Intenta de nuevo.")

def construir_datos_usuario():
    print("\n Resolver problema entero de Programación Lineal (Min Z = c·x)")
    n_vars = int(input("Número de variables: "))
    c = np.array(input_vector(f"Ingrese coeficientes de función objetivo (x1 a x{n_vars}): ", n_vars))

    n_rest = int(input("Número de restricciones: "))
    restricciones = []
    for i in range(n_rest):
        coef, signo, rhs = input_restriction(n_vars, i)
        restricciones.append((coef, signo, rhs))

    # Convertir a forma estándar (A x <= b)
    A_std, b_std = [], []
    for coef, signo, rhs in restricciones:
        coef = np.array(coef)
        if signo == ">=":
            coef = -coef
            rhs = -rhs
        elif signo == "=":
            print("  Restricciones de igualdad se dividirán en <= y >= equivalentes (solo se toma la versión <= para simplificación didáctica).")
        A_std.append(coef)
        b_std.append(rhs)
    A = np.array(A_std)
    b = np.array(b_std)
    return A, b, c

# ------------------------------
# Ejecución principal
# ------------------------------

if __name__ == "__main__":
    # 1️⃣ Construir datos a partir del input del usuario
    A, b, c = construir_datos_usuario()

    # 2️⃣ Construir tabla inicial (simplex)
    print("\nConstruyendo tabla inicial y resolviendo mediante método de Gomory...")
    tabla = construir_tabla_inicial(A, b, c)

    tablas = []          # para guardar cada iteración
    iter_count = 0
    cortes_previos = set()  # registro de filas ya cortadas

    # 3️⃣ Bucle principal: simplex + cortes de Gomory
    MAX_ITER = 30
    iter_count = 0

    while iter_count < MAX_ITER:
        iter_count += 1
        tabla = simplex(tabla)
        imprimir_tabla(tabla, iter_count)
        tablas.append(tabla.copy())
        tabla, added = aplicar_corte_gomory(tabla, cortes_previos)
        if not added:
            break

    # 4️⃣ Exportar resultados a Excel
    nombre_archivo = exportar_excel(tablas, A, b, c, archivo=None)

    print(f"\n✅ Proceso completado. Iteraciones realizadas: {len(tablas)}")
    print(f"📂 Archivo Excel generado: {nombre_archivo}")
