import numpy as np
import pandas as pd
from datetime import datetime
from openpyxl import Workbook
from openpyxl.utils import get_column_letter
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
from openpyxl.worksheet.dimensions import ColumnDimension

# -------------------------
#  Métodos numéricos (educativos)
# -------------------------

def imprimir_tabla(tabla, iteracion):
    print(f"\n Iteración {iteracion}")
    print(tabla.to_string(index=False))

def simplex(tabla: pd.DataFrame):
    """
    Simplex (tabla tipo canonical). Itera hasta optimalidad (fila Z >= 0).
    Retorna la tabla final (pandas DataFrame).
    Nota: tabla tiene filas: 0..m-1 restricciones, última fila 'Z'.
    Columnas: x1..xn, s1..sm, b
    """
    # Convierte índices si es necesario
    while True:
        # comprobar coeficientes de Z (última fila, todas columnas excepto 'b')
        z = tabla.loc['Z', tabla.columns[:-1]]
        if (z >= 0).all():
            break  # óptimo (minimización con z >= 0)
        # columna pivote: más negativo (menor)
        col_pivote = z.idxmin()
        # razones b / columna_pivote (solo filas de restricciones)
        col_vals = tabla.loc[tabla.index[:-1], col_pivote].astype(float)
        b_vals = tabla.loc[tabla.index[:-1], 'b'].astype(float)
        # si no hay coeficientes positivos => no acotado
        if (col_vals <= 0).all():
            raise ValueError("Problema no acotado en Simplex.")
        ratios = []
        for a_ij, b_i in zip(col_vals, b_vals):
            ratios.append(np.inf if a_ij <= 0 else b_i / a_ij)
        fila_pivote_idx = int(np.argmin(ratios))
        fila_pivote = tabla.index[fila_pivote_idx]
        pivote = float(tabla.at[fila_pivote, col_pivote])
        # dividir fila pivote por pivote
        tabla.loc[fila_pivote] = tabla.loc[fila_pivote] / pivote
        # limpiar otras filas
        for r in tabla.index:
            if r == fila_pivote:
                continue
            factor = tabla.at[r, col_pivote]
            tabla.loc[r] = tabla.loc[r] - factor * tabla.loc[fila_pivote]
    return tabla

def aplicar_corte_gomory(tabla: pd.DataFrame, cortes_previos: set):
    """
    Aplica un corte de Gomory a la fila básica con mayor fracción en b que
    aún no haya sido cortada. Inserta la nueva fila ANTES de la fila 'Z'.
    Retorna: (tabla_modificada, se_agrego_corte)
    """
    import numpy as np
    import pandas as pd

    TOL = 1e-6  # tolerancia para considerar un número como entero

    # obtener filas fraccionarias que no fueron cortadas
    fracc_rows = [
        r for r in tabla.index
        if r != 'Z' and r not in cortes_previos and abs(tabla.at[r,'b'] - round(tabla.at[r,'b'])) > TOL
    ]

    if not fracc_rows:
        # no hay más filas fraccionarias para cortar
        return tabla, False

    # seleccionar la fila con la mayor fracción de b
    r = max(fracc_rows, key=lambda r: tabla.at[r,'b'] - np.floor(tabla.at[r,'b']))
    b_val = float(tabla.at[r, 'b'])

    # coeficientes de la fila (excepto 'b')
    fila = tabla.loc[r, tabla.columns[:-1]].astype(float)
    frac_row = fila - np.floor(fila)
    frac_b = b_val - np.floor(b_val)

    # construir nueva fila: -frac_row y -frac_b
    new_coeffs = (-frac_row).tolist()
    new_row = new_coeffs + [-frac_b]

    # generar etiqueta única para el corte: G0, G1, ...
    idx_new = 0
    while f'G{idx_new}' in tabla.index:
        idx_new += 1
    label = f'G{idx_new}'

    # crear DataFrame de la nueva fila
    new_df = pd.DataFrame([new_row], columns=tabla.columns, index=[label])

    # insertar antes de 'Z'
    z_pos = tabla.index.get_loc('Z')
    tabla = pd.concat([tabla.iloc[:z_pos], new_df, tabla.iloc[z_pos:]])
    tabla.index = list(tabla.index)  # asegurar consistencia de índices

    # marcar fila original como cortada
    cortes_previos.add(r)

    # mensaje didáctico
    print(f"→ Corte de Gomory añadido: nueva fila '{label}' (proveniente de la fila '{r}', b = {b_val:.6f})")

    return tabla, True

def construir_tabla_inicial(A: np.ndarray, b: np.ndarray, c: np.ndarray):
    """
    Construye la tabla inicial tipo simplex (canonical) para A x <= b, x>=0
    Columnas: x1..xn, s1..sm, b
    Filas: m restricciones + fila 'Z'
    """
    m, n = A.shape[0], A.shape[1]
    I = np.eye(m)
    tableau = np.hstack([A, I, b.reshape(-1,1)])
    cols = [f"x{i+1}" for i in range(n)] + [f"s{j+1}" for j in range(m)] + ['b']
    tabla = pd.DataFrame(tableau, columns=cols)
    # fila Z
    z_row = np.hstack([-c, np.zeros(m + 1)])
    tabla.loc['Z'] = z_row
    # index rows as 0..m-1, then 'Z'
    tabla.index = list(range(m)) + ['Z']
    return tabla

def extraer_valores_x(tabla: pd.DataFrame, n_vars: int):
    """
    Dado el tableau final (con todas las restricciones finales, incluida Z),
    extrae los valores de las variables x1..xn tomando columnas canónicas (1 en una fila, 0 en otras).
    Si columna no es canónica => valor 0.
    Retorna vector numpy de tamaño n_vars (enteros).
    """
    x_vals = np.zeros(n_vars, dtype=float)
    restr_rows = [r for r in tabla.index if r != 'Z']
    for j in range(n_vars):
        col = tabla[f"x{j+1}"].astype(float)
        # check if column is unit vector among restriction rows
        col_restr = col.loc[restr_rows].values
        # comparar con vectores unitarios
        ones = np.isclose(col_restr, 1.0)
        zeros = np.isclose(col_restr, 0.0)
        if ones.sum() == 1 and zeros.sum() == len(col_restr)-1:
            # posición de 1
            row_idx = np.where(np.isclose(col_restr, 1.0))[0][0]
            row_label = restr_rows[row_idx]
            x_vals[j] = float(tabla.at[row_label, 'b'])
        else:
            x_vals[j] = 0.0
    # redondear a enteros (por cortes debería ser entero)
    x_int = np.round(x_vals).astype(int)
    return x_int

# -------------------------
#  Exportación a Excel (tema profesional oscuro + formulas didácticas)
# -------------------------

def crear_estilos_oscuro():
    # colores (profesional oscuro)
    dark_bg = "2B2B2B"       # fondo general
    header_bg = "1F4E79"     # azul oscuro para encabezados
    pivot_bg = "064E3B"      # verde oscuro para pivotes/cortes
    text_white = "FFFFFF"
    accent = "9AE6B4"        # verde claro para texto de pivote
    styles = {
        'dark_bg': dark_bg,
        'header_bg': header_bg,
        'pivot_bg': pivot_bg,
        'text_white': text_white,
        'accent': accent
    }
    return styles

def ajustar_column_widths(ws):
    for col in ws.columns:
        max_len = 0
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            if cell.value is None:
                continue
            s = str(cell.value)
            if len(s) > max_len:
                max_len = len(s)
        # margen
        ws.column_dimensions[col_letter].width = max(10, min(40, max_len + 2))

def exportar_excel(tablas, A, b, c, archivo=None):
    """
    tablas: lista de dataframes (cada iteración)
    A, b, c: arrays originales
    archivo: nombre (si None se crea dinámico)
    """
    if archivo is None:
        archivo = datetime.now().strftime("gomory_min_%Y%m%d_%H%M.xlsx")

    wb = Workbook()
    # Estilos/colors
    s = crear_estilos_oscuro()
    border = Border(left=Side(style="thin", color="444444"),
                    right=Side(style="thin", color="444444"),
                    top=Side(style="thin", color="444444"),
                    bottom=Side(style="thin", color="444444"))

    # ---------- Hoja Datos_Problema ----------
    ws_data = wb.active
    ws_data.title = "Datos_Problema"
    # encabezado
    ws_data["A1"].value = "Minimización - Gomory (Didáctico)"
    ws_data["A1"].font = Font(bold=True, color=s['text_white'])
    ws_data["A2"].value = "Fecha:"
    ws_data["B2"].value = datetime.now().strftime("%Y-%m-%d %H:%M")
    # Coeficiente c (fila con etiquetas)
    ws_data["A4"].value = "Coeficientes c:"
    ws_data["A4"].font = Font(bold=True, color=s['text_white'])
    for j, coef in enumerate(c, start=2):
        cell_label = ws_data.cell(row=4, column=j, value=f"c{j-1}")
        cell_label.font = Font(bold=True, color=s['text_white'])
        cell_val = ws_data.cell(row=5, column=j, value=float(coef))
        cell_val.number_format = "0.00"
        cell_val.font = Font(color=s['text_white'])
    # Matriz A
    start_row = 7
    ws_data.cell(row=start_row, column=1, value="Matriz A (cada fila = restricción)").font = Font(bold=True, color=s['text_white'])
    for i in range(A.shape[0]):
        ws_data.cell(row=start_row + 1 + i, column=1, value=f"r{i+1}").font = Font(bold=True, color=s['text_white'])
        for j in range(A.shape[1]):
            v = float(A[i, j])
            cell = ws_data.cell(row=start_row + 1 + i, column=2 + j, value=v)
            cell.number_format = "0.00"
            cell.font = Font(color=s['text_white'])
    # b
    ws_data.cell(row=start_row, column=3 + A.shape[1], value="b").font = Font(bold=True, color=s['text_white'])
    for i in range(len(b)):
        cell = ws_data.cell(row=start_row + 1 + i, column=3 + A.shape[1], value=float(b[i]))
        cell.number_format = "0.00"
        cell.font = Font(color=s['text_white'])

    # Aplicar fondo oscuro general para la hoja
    for row in ws_data.iter_rows(min_row=1, max_row=ws_data.max_row, min_col=1, max_col=ws_data.max_column):
        for cell in row:
            cell.fill = PatternFill(start_color=s['dark_bg'], end_color=s['dark_bg'], fill_type="solid")
            # headers already bold; ensure white text
            if cell.value is not None:
                cell.font = Font(color=s['text_white'], bold=cell.font.bold)

    ajustar_column_widths(ws_data)

    # ---------- Hoja Iteraciones ----------
    ws_iter = wb.create_sheet(title="Iteraciones")
    current_row = 1
    for it_idx, tabla in enumerate(tablas, start=1):
        # título
        ws_iter.cell(row=current_row, column=1, value=f"Iteración {it_idx}").font = Font(bold=True, color=s['text_white'])
        ws_iter.cell(row=current_row, column=1).fill = PatternFill(start_color=s['dark_bg'], end_color=s['dark_bg'], fill_type="solid")
        current_row += 1
        # encabezados
        cols = list(tabla.columns)
        for j, colname in enumerate(cols, start=1):
            cell = ws_iter.cell(row=current_row, column=j, value=colname)
            cell.font = Font(bold=True, color=s['text_white'])
            cell.fill = PatternFill(start_color=s['header_bg'], end_color=s['header_bg'], fill_type="solid")
            cell.alignment = Alignment(horizontal="center")
            cell.border = border
        current_row += 1
        # escribir filas
        for r_label in tabla.index:
            for j, colname in enumerate(cols, start=1):
                val = tabla.at[r_label, colname]
                ccell = ws_iter.cell(row=current_row, column=j)
                # Z row label printed as string
                if colname == 'b':
                    # siempre numérico
                    try:
                        ccell.value = float(val)
                        ccell.number_format = "0.00"
                    except:
                        ccell.value = val
                else:
                    # numeric if possible
                    try:
                        ccell.value = float(val)
                        ccell.number_format = "0.0000"
                    except:
                        ccell.value = str(val)
                ccell.font = Font(color=s['text_white'])
                ccell.fill = PatternFill(start_color=s['dark_bg'], end_color=s['dark_bg'], fill_type="solid")
                ccell.border = border
            # si fila es corte (G...), marcar con color pivot_bg
            if isinstance(r_label, str) and r_label.startswith('G'):
                for j in range(1, len(cols)+1):
                    ws_iter.cell(row=current_row, column=j).fill = PatternFill(start_color=s['pivot_bg'], end_color=s['pivot_bg'], fill_type="solid")
                    ws_iter.cell(row=current_row, column=j).font = Font(color=s['accent'], bold=True)
            current_row += 1
        current_row += 2  # espacio

    ajustar_column_widths(ws_iter)

    # ---------- Hoja Resumen_Final ----------
    ws_res = wb.create_sheet(title="Resumen_Final")
    ws_res["A1"].value = "Resumen Final"
    ws_res["A1"].font = Font(bold=True, color=s['text_white'])
    ws_res["A2"].value = "Número de iteraciones:"
    ws_res["B2"].value = len(tablas)
    ws_res["B2"].font = Font(color=s['text_white'])

    # Extraer última tabla y calcular x finales
    last_tabla = tablas[-1]
    n_vars = np.sum([1 for c in last_tabla.columns if c.startswith('x')])
    x_vals = extraer_valores_x(last_tabla, n_vars)

    # Escribir encabezados y x's
    ws_res["A4"].value = "Variable"
    ws_res["B4"].value = "Valor x_i"
    ws_res["C4"].value = "Coeficiente c_i (referencia)"
    ws_res["A4"].font = ws_res["B4"].font = ws_res["C4"].font = Font(bold=True, color=s['text_white'])
    for i in range(n_vars):
        ws_res.cell(row=5 + i, column=1, value=f"x{i+1}").font = Font(color=s['text_white'])
        # escribir valor x (numérico)
        ws_res.cell(row=5 + i, column=2, value=int(x_vals[i])).font = Font(color=s['text_white'])
        ws_res.cell(row=5 + i, column=2).number_format = "0"
        # escribir referencia al coef c en hoja Datos_Problema
        # En hoja Datos_Problema pusimos c's en fila 5 columnas B.. (col index = 2 + j)
        col_c_letter = get_column_letter(2 + i)  # porque en Datos_Problema c1 at (row=5,col=2)
        ws_res.cell(row=5 + i, column=3, value=f"=Datos_Problema!{col_c_letter}5")
        ws_res.cell(row=5 + i, column=3).font = Font(color=s['text_white'])
        ws_res.cell(row=5 + i, column=3).number_format = "0.00"

    # construir fórmula didáctica explicita: =B5*C5 + B6*C6 + ...
    terms = []
    for i in range(n_vars):
        xi_cell = f"{get_column_letter(2)}{5+i}"  # B5, B6 ...
        ci_cell = f"{get_column_letter(3)}{5+i}"  # C5, C6 ...
        terms.append(f"{xi_cell}*{ci_cell}")
    formula = "=" + " + ".join(terms) if terms else "=0"
    ws_res["A2"].font = Font(bold=True, color=s['text_white'])
    ws_res["A6"].value = "Z (calculado por fórmula didáctica):"
    ws_res["A6"].font = Font(bold=True, color=s['text_white'])
    ws_res["B6"].value = formula
    ws_res["B6"].font = Font(bold=True, color=s['text_white'])
    ws_res["B6"].number_format = "0.00"

    # oscurecer hoja resumen
    for row in ws_res.iter_rows(min_row=1, max_row=ws_res.max_row, min_col=1, max_col=ws_res.max_column):
        for cell in row:
            if cell.value is None:
                continue
            cell.fill = PatternFill(start_color=s['dark_bg'], end_color=s['dark_bg'], fill_type="solid")
            if cell.font is None:
                cell.font = Font(color=s['text_white'])
            else:
                cell.font = Font(color=cell.font.color.rgb if cell.font.color else s['text_white'], bold=cell.font.bold)

    ajustar_column_widths(ws_res)

    # Guardar archivo
    wb.save(archivo)
    return archivo

# -------------------------
#  Demo / Ejecución educativa
# -------------------------

if __name__ == "__main__":
    # Ejemplo (puedes sustituir por entrada del usuario):
    # min Z = x1 + x2
    # s.a.
    # 2 x1 + 1 x2 <= 4
    # 1 x1 + 2 x2 <= 5
    # x >= 0, enteros

    A = np.array([[2.0, 1.0],
                  [1.0, 2.0]])
    b = np.array([4.0, 5.0])
    c = np.array([1.0, 1.0])

    # Construir tabla inicial
    tabla0 = construir_tabla_inicial(A, b, c)

    tablas = []
    tabla = tabla0.copy()
    iter_count = 0
    # iterar: simplex -> si fraccional agregar corte -> repetir
    while True:
        iter_count += 1
        tabla = simplex(tabla)
        imprimir_tabla(tabla, iter_count)
        tablas.append(tabla.copy())
        tabla, added = aplicar_corte_gomory(tabla)
        if not added:
            break
        # si agregamos corte, la tabla tiene una nueva fila; seguir al siguiente ciclo
    # exportar todo
    nombre_archivo = exportar_excel(tablas, A, b, c, archivo=None)
    print(f"\n Proceso completado. Iteraciones realizadas: {len(tablas)}")
    print(f"Archivo generado: {nombre_archivo}")
