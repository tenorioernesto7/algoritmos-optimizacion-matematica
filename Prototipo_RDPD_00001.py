import tkinter as tk
from tkinter import messagebox
import pandas as pd
import shap
import matplotlib.pyplot as plt
from sklearn.tree import DecisionTreeClassifier, export_text, plot_tree
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix, ConfusionMatrixDisplay, roc_curve, auc
import numpy as np
from PIL import Image, ImageTk

class FormularioRDPD00001GUI:
    def __init__(self):
        self.root = tk.Tk()
        #Comandos de control y verificación que se activan para pruebas
        #self.root.title("Simulador de Créditos Personales")
        #self.root.configure(bg="#001f3f")
        #self.root.geometry("900x750")
        self.root.withdraw()  # Oculta la ventana principal al inicio
        self.ventana_bienvenida()

    def ventana_bienvenida(self):
        bienvenida = tk.Toplevel()
        bienvenida.title("Bienvenido al sistema automatizado de Júpiter GYM")
        bienvenida.geometry("500x500")
        bienvenida.configure(bg="#001f3f")

        font_titulo = ("Arial", 14, "bold")
        font_normal = ("Arial", 12)

        tk.Label(bienvenida, text="Júpiter GYM, CA\n",
                 bg="#001f3f", fg="white", font=font_normal).pack(pady=5)

        tk.Label(bienvenida, text="Bienvenidos al sistema automatizado\nde registro de datos personales y dirección",
                 bg="#001f3f", fg="white", font=font_titulo, justify="center").pack(pady=30)

        tk.Label(bienvenida, text="Diseñado por Ernesto Rafel Tenorio",
                 bg="#001f3f", fg="white", font=font_normal).pack(pady=5)

        tk.Label(bienvenida, text="Revisado por el Profesor Luís Pinto",
                 bg="#001f3f", fg="white", font=font_normal).pack(pady=5)

        tk.Button(bienvenida, text="Iniciar Registro", font=font_normal, command=lambda: [bienvenida.destroy(), self.ventana_principal()]).pack(pady=20)

    def ventana_principal(self):
        self.root.deiconify()  # Muestra la ventana principal
        self.root.title("Formulario de Registro RDPD-00001")
        self.root.configure(bg="#001f3f")
        self.root.geometry("900x750")

        self.entradas = {}

        self.campos = [
            "CI_persona", "CI_usu", "Nombre1", "Nombre2", "Apellido1", "Apellido2", "Sexo",
            "Edad", "Teléfono", "Email", "ID_dirección", "Casa", "Calle", "Ciudad"
        ]

        self.entradas = {}

        for i, campo in enumerate(self.campos):
            label = tk.Label(self.root, text=campo, bg="#001f3f", fg="White", font=("Arial", 12, "bold"), anchor="w", justify="left")
            label.grid(row=i, column=0, sticky="w", pady=5, padx=10)
            entry = tk.Entry(self.root, width=40)
            entry.grid(row=i, column=1, pady=5)
            self.entradas[campo] = entry

        tk.Button(self.root, text="Enviar", command=self.root.quit, font=("Arial", 12, "bold")).grid(row=15, column=3, pady=10)
        tk.Button(self.root, text="Limpiar", command=self.limpiar, font=("Arial", 12, "bold")).grid(row=15, column=4, pady=10)
        tk.Button(self.root, text="Salir", command=self.root.quit, font=("Arial", 12, "bold")).grid(row=15, column=5, pady=10)

        try:
            imagen = Image.open("JupiterGYM.jpg")  # Reemplazá con tu nombre real
            imagen = imagen.resize((300, 300), Image.LANCZOS)  # Ajustá el tamaño si querés
            imagen_tk = ImageTk.PhotoImage(imagen)
            label_imagen = tk.Label(self.root, image=imagen_tk, bg="#001f3f")
            label_imagen.image = imagen_tk  # ⬅️ Esta línea evita que Python elimine la imagen de memoria
            label_imagen.grid(row=0, column=2, rowspan=10, padx=10, pady=10)
        except Exception as e:
            print("No se pudo cargar la imagen:", e)

    def limpiar(self):
        for campo in self.entradas.values():
            campo.delete(0, tk.END)

if __name__ == "__main__":
    app = FormularioRDPD00001GUI()
    app.root.mainloop()  # Llamamos a mainloop() después de que la interfaz se haya configurado.
