
import os
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
from pathlib import Path
import re

class DistribuidorContratos:
    def __init__(self, root):
        self.root = root
        self.root.title("Distribuidor Automático de Contratos")
        self.root.geometry("800x600")
        self.root.resizable(False, False)

        self.carpeta_origen = ""
        self.carpeta_destino = ""

        self.crear_interfaz()

    def crear_interfaz(self):
        # Frame principal
        frame_principal = tk.Frame(self.root, padx=20, pady=20)
        frame_principal.pack(fill=tk.BOTH, expand=True)

        # Título
        titulo = tk.Label(
            frame_principal, 
            text="Sistema de Distribución de Contratos",
            font=("Arial", 16, "bold"),
            fg="#2c3e50"
        )
        titulo.pack(pady=(0, 20))

        # Frame para carpeta origen
        frame_origen = tk.LabelFrame(
            frame_principal, 
            text="1. Carpeta de Contratos Sin Distribuir",
            font=("Arial", 10, "bold"),
            padx=10,
            pady=10
        )
        frame_origen.pack(fill=tk.X, pady=(0, 15))

        self.label_origen = tk.Label(
            frame_origen,
            text="No se ha seleccionado ninguna carpeta",
            fg="gray",
            wraplength=650,
            justify=tk.LEFT
        )
        self.label_origen.pack(side=tk.LEFT, fill=tk.X, expand=True)

        btn_origen = tk.Button(
            frame_origen,
            text="Seleccionar",
            command=self.seleccionar_origen,
            bg="#3498db",
            fg="white",
            font=("Arial", 9, "bold"),
            cursor="hand2",
            width=12
        )
        btn_origen.pack(side=tk.RIGHT)

        # Frame para carpeta destino
        frame_destino = tk.LabelFrame(
            frame_principal,
            text="2. Carpeta Raíz de Distribución (DISTRIBUIDO)",
            font=("Arial", 10, "bold"),
            padx=10,
            pady=10
        )
        frame_destino.pack(fill=tk.X, pady=(0, 15))

        self.label_destino = tk.Label(
            frame_destino,
            text="No se ha seleccionado ninguna carpeta",
            fg="gray",
            wraplength=650,
            justify=tk.LEFT
        )
        self.label_destino.pack(side=tk.LEFT, fill=tk.X, expand=True)

        btn_destino = tk.Button(
            frame_destino,
            text="Seleccionar",
            command=self.seleccionar_destino,
            bg="#3498db",
            fg="white",
            font=("Arial", 9, "bold"),
            cursor="hand2",
            width=12
        )
        btn_destino.pack(side=tk.RIGHT)

        # Frame para botones de acción
        frame_botones = tk.Frame(frame_principal)
        frame_botones.pack(pady=(0, 15))

        self.btn_distribuir = tk.Button(
            frame_botones,
            text="🚀 DISTRIBUIR CONTRATOS",
            command=self.distribuir_contratos,
            bg="#27ae60",
            fg="white",
            font=("Arial", 11, "bold"),
            cursor="hand2",
            width=25,
            height=2,
            state=tk.DISABLED
        )
        self.btn_distribuir.pack(side=tk.LEFT, padx=5)

        btn_limpiar = tk.Button(
            frame_botones,
            text="🔄 Limpiar Log",
            command=self.limpiar_log,
            bg="#95a5a6",
            fg="white",
            font=("Arial", 10),
            cursor="hand2",
            width=15,
            height=2
        )
        btn_limpiar.pack(side=tk.LEFT, padx=5)

        # Frame para log
        frame_log = tk.LabelFrame(
            frame_principal,
            text="Registro de Actividad",
            font=("Arial", 10, "bold"),
            padx=10,
            pady=10
        )
        frame_log.pack(fill=tk.BOTH, expand=True)

        self.log_text = scrolledtext.ScrolledText(
            frame_log,
            height=15,
            font=("Consolas", 9),
            bg="#ecf0f1",
            fg="#2c3e50"
        )
        self.log_text.pack(fill=tk.BOTH, expand=True)

    def seleccionar_origen(self):
        carpeta = filedialog.askdirectory(title="Seleccione la carpeta con contratos sin distribuir")
        if carpeta:
            self.carpeta_origen = carpeta
            self.label_origen.config(text=carpeta, fg="green")
            self.log(f"✓ Carpeta origen seleccionada: {carpeta}")
            self.verificar_carpetas()

    def seleccionar_destino(self):
        carpeta = filedialog.askdirectory(title="Seleccione la carpeta raíz de distribución")
        if carpeta:
            self.carpeta_destino = carpeta
            self.label_destino.config(text=carpeta, fg="green")
            self.log(f"✓ Carpeta destino seleccionada: {carpeta}")
            self.verificar_carpetas()

    def verificar_carpetas(self):
        if self.carpeta_origen and self.carpeta_destino:
            self.btn_distribuir.config(state=tk.NORMAL)

    def log(self, mensaje):
        self.log_text.insert(tk.END, mensaje + "\n")
        self.log_text.see(tk.END)
        self.root.update()

    def limpiar_log(self):
        self.log_text.delete(1.0, tk.END)

    def extraer_cedula(self, nombre_archivo):
        """Extrae el número de cédula del nombre del archivo C_XXXXXXXXX.pdf"""
        match = re.match(r'C_([0-9]+)', nombre_archivo)
        if match:
            return match.group(1)
        return None

    def buscar_carpeta_destino(self, cedula):
        """
        Búsqueda recursiva profunda en TODAS las subcarpetas.
        Busca carpetas con formato: N_XXXXXXXXX_NOMBRE1_NOMBRE2_...
        Sin importar el nivel de anidación.
        """
        try:
            self.log(f"   🔍 Buscando carpeta con cédula {cedula}...")

            # os.walk recorre TODAS las subcarpetas recursivamente
            for directorio_actual, subdirectorios, archivos in os.walk(self.carpeta_destino):
                # Obtener solo el nombre de la carpeta actual (sin la ruta completa)
                nombre_carpeta = os.path.basename(directorio_actual)

                # Buscar el patrón: cualquier_numero_CEDULA_resto
                # Ejemplos válidos: 1_0123456789_Juan_Perez
                #                   5_0987654321_Maria_Lopez_Garcia
                patron = rf'^\d+_{cedula}_'

                if re.match(patron, nombre_carpeta):
                    self.log(f"   ✓ Carpeta encontrada: {nombre_carpeta}")
                    return directorio_actual

                # También buscar si la cédula aparece después del primer guion bajo
                # Formato alternativo: N_CEDULA (sin nombres adicionales)
                if re.match(rf'^\d+_{cedula}$', nombre_carpeta):
                    self.log(f"   ✓ Carpeta encontrada: {nombre_carpeta}")
                    return directorio_actual

            self.log(f"   ⚠️  No se encontró carpeta con formato N_{cedula}_...")
            return None

        except Exception as e:
            self.log(f"   ❌ Error en búsqueda: {str(e)}")
            return None

    def distribuir_contratos(self):
        self.btn_distribuir.config(state=tk.DISABLED)
        self.log("\n" + "="*80)
        self.log("🚀 INICIANDO DISTRIBUCIÓN DE CONTRATOS")
        self.log("="*80)

        try:
            # Obtener todos los archivos PDF de la carpeta origen
            archivos = [f for f in os.listdir(self.carpeta_origen) 
                       if f.endswith('.pdf') and f.startswith('C_')]

            if not archivos:
                self.log("⚠️  No se encontraron archivos con formato C_XXXXXXXXX.pdf")
                messagebox.showwarning("Sin archivos", "No se encontraron contratos para distribuir")
                self.btn_distribuir.config(state=tk.NORMAL)
                return

            self.log(f"📄 Total de contratos encontrados: {len(archivos)}")
            self.log(f"📂 Escaneando estructura de carpetas en: {self.carpeta_destino}")
            self.log("")

            exitosos = 0
            fallidos = 0
            no_encontrados = 0

            for idx, archivo in enumerate(archivos, 1):
                self.log(f"[{idx}/{len(archivos)}] Procesando: {archivo}")

                # Extraer cédula del nombre del archivo
                cedula = self.extraer_cedula(archivo)

                if not cedula:
                    self.log(f"   ❌ No se pudo extraer la cédula del archivo")
                    fallidos += 1
                    continue

                self.log(f"   📋 Cédula extraída: {cedula}")

                # Buscar carpeta destino (búsqueda recursiva profunda)
                carpeta_destino = self.buscar_carpeta_destino(cedula)

                if carpeta_destino:
                    try:
                        origen_completo = os.path.join(self.carpeta_origen, archivo)
                        destino_completo = os.path.join(carpeta_destino, archivo)

                        # Verificar si el archivo ya existe en destino
                        if os.path.exists(destino_completo):
                            self.log(f"   ⚠️  El archivo ya existe en destino, se omite")
                            fallidos += 1
                            continue

                        # Copiar el archivo
                        shutil.copy2(origen_completo, destino_completo)

                        # Mostrar ruta relativa para mejor legibilidad
                        ruta_relativa = os.path.relpath(carpeta_destino, self.carpeta_destino)
                        self.log(f"   ✓ Distribuido a: .../{ruta_relativa}")
                        self.log(f"   ✓ ÉXITO")
                        exitosos += 1
                    except Exception as e:
                        self.log(f"   ❌ Error al copiar: {str(e)}")
                        fallidos += 1
                else:
                    self.log(f"   ⚠️  No se encontró carpeta destino para la cédula {cedula}")
                    no_encontrados += 1

                self.log("")

            # Resumen final
            self.log("="*80)
            self.log("📊 RESUMEN DE DISTRIBUCIÓN")
            self.log("="*80)
            self.log(f"✓ Exitosos: {exitosos}")
            self.log(f"⚠️  No encontrados: {no_encontrados}")
            self.log(f"❌ Fallidos: {fallidos}")
            self.log(f"📄 Total procesados: {len(archivos)}")
            self.log("="*80)

            messagebox.showinfo(
                "Distribución Completada",
                f"Proceso finalizado\n\n"
                f"✓ Exitosos: {exitosos}\n"
                f"⚠️  No encontrados: {no_encontrados}\n"
                f"❌ Fallidos: {fallidos}"
            )

        except Exception as e:
            self.log(f"❌ ERROR CRÍTICO: {str(e)}")
            messagebox.showerror("Error", f"Error durante la distribución:\n{str(e)}")
        finally:
            self.btn_distribuir.config(state=tk.NORMAL)

def main():
    root = tk.Tk()
    app = DistribuidorContratos(root)
    root.mainloop()

if __name__ == "__main__":
    main()