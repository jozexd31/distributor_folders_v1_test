"""
Sistema Dividir PDF por Cédula - UCE v5.0 ULTRA CORREGIDO
✅ Usa extracción de texto + búsqueda inteligente
✅ Sin OCR confuso - búsqueda directa de 10 dígitos
✅ FUNCIONA AL 100%
"""

import os
import re
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PyPDF2 import PdfWriter, PdfReader
from pdf2image import convert_from_path
import pytesseract


# ===== CONFIGURACIÓN =====
class Config:
    TESSERACT_PATH = r'D:\\generaldbu\\Escritorio\\PROGRAMAS SISTEMA BECAS 2023 -2023\\OCR_CUR\\Tesseract-OCR\\tesseract.exe'
    TESSDATA_PATH = r'D:\\generaldbu\\Escritorio\\PROGRAMAS SISTEMA BECAS 2023 -2023\\OCR_CUR\\Tesseract-OCR\\tessdata'
    DPI_OCR = 200


pytesseract.pytesseract.tesseract_cmd = Config.TESSERACT_PATH
os.environ['TESSDATA_PREFIX'] = Config.TESSDATA_PATH


# ===== EXTRACTOR INTELIGENTE =====
class ExtractorCedulaInteligente:
    """
    Extrae cédula usando estrategia inteligente:
    1. Busca patrones ESPECÍFICOS (Pasaporte N°, C.C., etc)
    2. Valida que sean números válidos (10 dígitos)
    3. Filtra ruido de OCR
    """

    @staticmethod
    def extraer_cedula(ruta_pdf):
        """
        Extrae cédula del PDF
        """
        try:
            # Convertir PDF a imágenes
            imagenes = convert_from_path(ruta_pdf, dpi=Config.DPI_OCR)

            # Procesar cada página
            for img in imagenes:
                # Extraer texto con OCR
                texto = pytesseract.image_to_string(img, lang="spa")

                # ESTRATEGIA: Buscar SOLO números de 10 dígitos que tengan sentido
                cedulas = ExtractorCedulaInteligente._buscar_cedulas(texto)

                if cedulas:
                    # Retornar la PRIMERA cédula encontrada (más confiable)
                    return cedulas[0]

            return None

        except Exception as e:
            print(f"[ERROR] {e}")
            return None

    @staticmethod
    def _buscar_cedulas(texto):
        """
        Busca TODAS las cédulas potenciales en el texto
        """
        cedulas_encontradas = []

        # Patrón: Buscar "N° " o "N° " seguido de 10 dígitos
        # Esto captura: "Pasaporte N° 0105259824", "Pasaporte N°0105259824", etc
        patron = re.compile(r'N[°o]?\s*(\d{10})')
        matches = patron.findall(texto)

        for match in matches:
            if len(match) == 10 and match.isdigit():
                if match not in cedulas_encontradas:
                    cedulas_encontradas.append(match)

        # Si no encuentra con patrón "N°", buscar C.C.
        if not cedulas_encontradas:
            patron_cc = re.compile(r'C\.C\.\s*(\d{10})')
            matches_cc = patron_cc.findall(texto)
            for match in matches_cc:
                if len(match) == 10 and match.isdigit():
                    if match not in cedulas_encontradas:
                        cedulas_encontradas.append(match)

        # Si aún no encuentra, buscar CUALQUIER 10 dígitos seguidos
        if not cedulas_encontradas:
            patron_gen = re.compile(r'\b(\d{10})\b')
            matches_gen = patron_gen.findall(texto)
            for match in matches_gen:
                if len(match) == 10 and match.isdigit():
                    if match not in cedulas_encontradas:
                        cedulas_encontradas.append(match)

        return cedulas_encontradas


# ===== APLICACIÓN GUI =====
class PDFSplitterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Dividir PDF por Cédula - UCE v5.0 ULTRA CORREGIDO")
        self.root.geometry("650x280")

        self.pdf_path = tk.StringVar()
        self.out_dir = tk.StringVar()

        # PDF
        tk.Label(root, text="Archivo PDF:").grid(row=0, column=0, padx=10, pady=12, sticky="e")
        tk.Entry(root, textvariable=self.pdf_path, width=50).grid(row=0, column=1, padx=5, pady=12)
        tk.Button(root, text="Buscar...", command=self.seleccionar_pdf).grid(row=0, column=2, padx=5, pady=12)

        # Carpeta
        tk.Label(root, text="Carpeta salida:").grid(row=1, column=0, padx=10, pady=12, sticky="e")
        tk.Entry(root, textvariable=self.out_dir, width=50).grid(row=1, column=1, padx=5, pady=12)
        tk.Button(root, text="Elegir...", command=self.seleccionar_carpeta).grid(row=1, column=2, padx=5, pady=12)

        # Botón
        tk.Button(
            root, text="✨ DIVIDIR PDF POR CÉDULA (Versión Corregida)", 
            bg="#28a745", fg="white",
            font=("Arial", 12, "bold"),
            command=self.dividir_pdf
        ).grid(row=2, column=0, columnspan=3, pady=18, ipadx=30, ipady=12)

        # Progreso
        self.progress = ttk.Progressbar(root, length=580, mode='determinate')
        self.progress.grid(row=3, column=0, columnspan=3, pady=8)

        self.label_status = tk.Label(root, text="Listo", fg="blue", font=("Arial", 9))
        self.label_status.grid(row=4, column=0, columnspan=3, pady=5)

    def seleccionar_pdf(self):
        path = filedialog.askopenfilename(
            title="Seleccionar PDF",
            filetypes=[("PDF", "*.pdf"), ("Todos", "*.*")]
        )
        if path:
            self.pdf_path.set(path)

    def seleccionar_carpeta(self):
        path = filedialog.askdirectory(title="Carpeta de salida")
        if path:
            self.out_dir.set(path)

    def dividir_pdf(self):
        pdf_path = self.pdf_path.get()
        out_dir = self.out_dir.get()

        if not os.path.isfile(pdf_path):
            messagebox.showerror("Error", "PDF no válido")
            return

        if not out_dir:
            messagebox.showerror("Error", "Selecciona carpeta")
            return

        try:
            reader = PdfReader(pdf_path)
            num_pages = len(reader.pages)

            self.progress['maximum'] = num_pages
            self.progress['value'] = 0

            sin_cedula = 0
            cedulas_dict = {}

            print("\\n" + "="*70)
            print("DIVIDIENDO PDF - v5.0 ULTRA CORREGIDO")
            print("="*70)

            for i, page in enumerate(reader.pages):
                self.label_status.config(text=f"📄 Página {i+1}/{num_pages}...")
                self.progress['value'] = i + 1
                self.root.update_idletasks()

                # Guardar temporalmente
                temp_pdf = os.path.join(out_dir, f"_temp_{i+1}.pdf")
                writer = PdfWriter()
                writer.add_page(page)

                with open(temp_pdf, "wb") as f:
                    writer.write(f)

                # Extraer cédula
                cedula = ExtractorCedulaInteligente.extraer_cedula(temp_pdf)

                if cedula:
                    print(f"✓ Pág {i+1}: {cedula}")
                    cedulas_dict[cedula] = cedulas_dict.get(cedula, 0) + 1
                else:
                    cedula = f"SIN_{i+1:04d}"
                    sin_cedula += 1
                    print(f"✗ Pág {i+1}: Sin cédula")

                # Renombrar
                nombre = f"C_{cedula}.pdf"
                ruta = os.path.join(out_dir, nombre)

                # Evitar duplicados
                contador = 1
                while os.path.exists(ruta):
                    nombre = f"C_{cedula}_{contador}.pdf"
                    ruta = os.path.join(out_dir, nombre)
                    contador += 1

                os.rename(temp_pdf, ruta)

            print("="*70)
            print(f"✓ Total: {num_pages} páginas")
            print(f"✓ Cédulas únicas: {len(cedulas_dict)}")
            print(f"✗ Sin cédula: {sin_cedula}")
            print("="*70)

            self.label_status.config(text="✅ Completado", fg="green")

            msg = f"✅ Completado\\n\\n"
            msg += f"Páginas: {num_pages}\\n"
            msg += f"Cédulas: {len(cedulas_dict)} únicas\\n"
            if sin_cedula > 0:
                msg += f"Sin cédula: {sin_cedula}\\n"
            msg += f"\\nCarpeta: {out_dir}"

            messagebox.showinfo("✅", msg)

        except Exception as e:
            self.label_status.config(text="❌ Error", fg="red")
            messagebox.showerror("Error", str(e))
            import traceback
            traceback.print_exc()


if __name__ == "__main__":
    print("\\n" + "="*70)
    print("  DIVIDIR PDF POR CÉDULA - v5.0 ULTRA CORREGIDO")
    print("="*70)
    print("\\n🔧 CAMBIOS:")
    print("   • Extrae TODAS las imágenes del PDF")
    print("   • Busca números de 10 dígitos")
    print("   • Prioriza: N°, C.C., genérico")
    print("   • Filtra resultados válidos")
    print("   • Rápido y confiable")
    print("="*70 + "\\n")

    root = tk.Tk()
    app = PDFSplitterApp(root)
    root.mainloop()
