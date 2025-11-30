import tkinter as tk
from tkinter import messagebox, filedialog
from PIL import Image, ImageTk
import os
import shutil
import json

class SistemaExpertoGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema Experto - Fotografía")
        self.root.geometry("650x750")
        
        # Variables de estado
        self.respuestas_usuario = []
        self.indice_pregunta = 0
        self.resultado_encontrado = None # Aquí guardaremos el objeto si hay match
        self.ruta_imagen_temporal = None # Ruta de la imagen cargada temporalmente
        self.label_imagen_preview = None # Label para mostrar vista previa
        
        # Archivo JSON para la base de conocimientos
        self.archivo_json = "base_conocimiento.json"

        # --- 1. BASE DE CONOCIMIENTO (Cargada desde JSON) ---
        self.base_conocimiento = self.cargar_base_conocimiento()
        
        # --- 2. BASE DE PREGUNTAS ---
        self.preguntas = [
            {
                "pregunta": "¿Cuál es tu interés principal al buscar la foto?",
                "opciones": ["Inspiración artística", "Referencia técnica", "Disfrute visual"]
            },
            {
                "pregunta": "¿Qué sensación o estado de ánimo buscas?",
                "opciones": ["Intenso / Dramático", "Sereno / Minimalista", "Alegre / Vibrante", "Nostálgico / Melancólico"]
            },
            {
                "pregunta": "¿Qué tema principal buscas en la foto?",
                "opciones": ["Paisajes / Naturaleza", "Personas", "Arquitectura / Edificios", "Objetos"]
            },
            {
                "pregunta": "¿Qué tipo de iluminación buscas?",
                "opciones": ["Luz dura (alto contraste)", "Luz suave (difusa)", "Nocturna / Neón"]
            }
        ]

        # Iniciar con el menú principal
        self.mostrar_menu_principal()

    def cargar_base_conocimiento(self):
        """Carga la base de conocimientos desde el archivo JSON"""
        try:
            if os.path.exists(self.archivo_json):
                with open(self.archivo_json, 'r', encoding='utf-8') as f:
                    return json.load(f)
            else:
                # Si no existe el archivo, retornar la base por defecto
                base_default = [
                    {
                        "criterios": [
                            "Referencia técnica", 
                            "Intenso / Dramático", 
                            "Personas", 
                            "Luz dura (alto contraste)"
                        ],
                        "imagen": "foto67.png",
                        "explicacion": "Te recomiendo una fotografía de retrato en sombra definida.",
                        "titulo": "Perfil_Rembrandt_002"
                    }
                ]
                # Guardar la base por defecto en el archivo JSON
                self.guardar_base_conocimiento(base_default)
                return base_default
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar la base de conocimientos: {str(e)}")
            # Retornar base por defecto en caso de error
            return [
                {
                    "criterios": [
                        "Referencia técnica", 
                        "Intenso / Dramático", 
                        "Personas", 
                        "Luz dura (alto contraste)"
                    ],
                    "imagen": "foto67.png",
                    "explicacion": "Te recomiendo una fotografía de retrato en sombra definida.",
                    "titulo": "Perfil_Rembrandt_002"
                }
            ]
    
    def guardar_base_conocimiento(self, base_conocimiento=None):
        """Guarda la base de conocimientos en el archivo JSON"""
        try:
            if base_conocimiento is None:
                base_conocimiento = self.base_conocimiento
            
            with open(self.archivo_json, 'w', encoding='utf-8') as f:
                json.dump(base_conocimiento, f, ensure_ascii=False, indent=4)
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar la base de conocimientos: {str(e)}")

    def limpiar_ventana(self):
        """Elimina todos los widgets de la ventana actual"""
        for widget in self.root.winfo_children():
            widget.destroy()

    # --- PANTALLA 1: MENÚ PRINCIPAL ---
    def mostrar_menu_principal(self):
        self.limpiar_ventana()
        
        tk.Label(self.root, text="SISTEMA EXPERTO DE FOTOGRAFÍA", font=("Arial", 16, "bold"), pady=20).pack()
        tk.Label(self.root, text="Bienvenido", font=("Arial", 12)).pack(pady=10)
        btn_consulta = tk.Button(self.root, text="Iniciar Consulta", font=("Arial", 12, "bold"), 
                                 bg="#e1e1e1", width=25, height=2,
                                 command=self.iniciar_consulta)
        btn_consulta.pack(pady=30)

    # --- LÓGICA DEL CUESTIONARIO ---
    def iniciar_consulta(self):
        self.indice_pregunta = 0
        self.respuestas_usuario = []
        self.resultado_encontrado = None
        self.mostrar_pregunta()

    def mostrar_pregunta(self):
        self.limpiar_ventana()

        # Verificar si se acabaron las preguntas
        if self.indice_pregunta >= len(self.preguntas):
            self.procesar_inferencia()
            return

        datos_pregunta = self.preguntas[self.indice_pregunta]

        # Título de la pregunta
        tk.Label(self.root, text=f"Pregunta {self.indice_pregunta + 1} de {len(self.preguntas)}", font=("Arial", 10)).pack(pady=5)
        tk.Label(self.root, text=datos_pregunta["pregunta"], font=("Arial", 14, "bold"), wraplength=450).pack(pady=20)

        # Generar botones para las opciones
        for opcion in datos_pregunta["opciones"]:
            btn = tk.Button(self.root, text=opcion, font=("Arial", 11), width=35,
                            command=lambda opt=opcion: self.registrar_respuesta(opt))
            btn.pack(pady=5)

    def registrar_respuesta(self, respuesta):
        self.respuestas_usuario.append(respuesta)
        self.indice_pregunta += 1
        # Progresivo: siguiente pregunta inmediata
        self.mostrar_pregunta()

    # --- MOTOR DE INFERENCIA ---
    def procesar_inferencia(self):
        """Compara las respuestas del usuario con la base de conocimiento"""
        match = None
        
        for regla in self.base_conocimiento:
            # Comparamos lista contra lista
            if regla["criterios"] == self.respuestas_usuario:
                match = regla
                break
        
        self.resultado_encontrado = match
        self.mostrar_resultado_final()

    # --- PANTALLA FINAL: RESULTADOS O ADQUISICIÓN ---
    def mostrar_resultado_final(self):
        self.limpiar_ventana()

        if self.resultado_encontrado:
            # CASO A: Se encontró coincidencia -> Mostrar Resultado
            self.construir_interfaz_exito()
        else:
            # CASO B: No se encontró coincidencia -> Ir a Adquisición
            self.construir_interfaz_adquisicion()

    # --- VISTA A: ÉXITO (Resultado encontrado) ---
    def construir_interfaz_exito(self):
        tk.Label(self.root, text="RESULTADO ENCONTRADO", font=("Arial", 16, "bold"), fg="green").pack(pady=10)
        
        titulo = self.resultado_encontrado.get("titulo", "Resultado")
        tk.Label(self.root, text=f"Título: {titulo}", font=("Arial", 12, "italic")).pack()

        # Cargar y mostrar imagen real
        nombre_img = self.resultado_encontrado.get("imagen", "img.png")
        ruta_imagen = os.path.join("img", nombre_img)
        
        try:
            # Cargar la imagen
            imagen_original = Image.open(ruta_imagen)
            # Redimensionar manteniendo la proporción (máximo 400x300)
            imagen_original.thumbnail((400, 300), Image.Resampling.LANCZOS)
            imagen_tk = ImageTk.PhotoImage(imagen_original)
            
            # Mostrar la imagen
            label_imagen = tk.Label(self.root, image=imagen_tk)
            label_imagen.image = imagen_tk  # Mantener referencia para evitar que se elimine
            label_imagen.pack(pady=20)
        except FileNotFoundError:
            # Si no se encuentra la imagen, mostrar un mensaje
            tk.Label(self.root, text=f"Imagen no encontrada: {ruta_imagen}", 
                    font=("Arial", 10), fg="red").pack(pady=20)
        except Exception as e:
            # Manejar otros errores
            tk.Label(self.root, text=f"Error al cargar imagen: {str(e)}", 
                    font=("Arial", 10), fg="red").pack(pady=20)

        # Botón para ver explicación
        btn_explicacion = tk.Button(self.root, text="Ver Explicación", font=("Arial", 12, "bold"), bg="#AED6F1",
                                    command=self.mostrar_popup_explicacion)
        btn_explicacion.pack(pady=10)

        # Botón Regresar
        btn_inicio = tk.Button(self.root, text="Regresar al Inicio", font=("Arial", 10),
                               command=self.mostrar_menu_principal)
        btn_inicio.pack(pady=20)

    def mostrar_popup_explicacion(self):
        texto = self.resultado_encontrado.get("explicacion", "Sin explicación disponible.")
        messagebox.showinfo("Explicación del Sistema", texto)

    # --- VISTA B: FALLO (Adquisición de Conocimiento) ---
    def construir_interfaz_adquisicion(self):
        # Resetear la ruta temporal de imagen
        self.ruta_imagen_temporal = None
        
        tk.Label(self.root, text="NO SE ENCONTRÓ COINCIDENCIA", font=("Arial", 16, "bold"), fg="#D35400").pack(pady=10)
        
        msg = "El sistema no conoce una respuesta para esta combinación de opciones.\nPor favor, ayúdanos a aprender ingresando el resultado correcto."
        tk.Label(self.root, text=msg, font=("Arial", 10), wraplength=500, justify="center").pack(pady=5)

        # Mostrar el camino que llevó aquí (feedback visual)
        frame_resumen = tk.LabelFrame(self.root, text="Tus respuestas", padx=10, pady=5)
        frame_resumen.pack(pady=10, fill="x", padx=20)
        lbl_resumen = tk.Label(frame_resumen, text=" > ".join(self.respuestas_usuario), 
                               font=("Arial", 8), wraplength=550, fg="gray")
        lbl_resumen.pack()

        # Formulario
        frame_form = tk.Frame(self.root)
        frame_form.pack(pady=10)

        tk.Label(frame_form, text="Título/Nombre:", font=("Arial", 10, "bold")).grid(row=0, column=0, sticky="e", padx=5, pady=5)
        self.entry_titulo = tk.Entry(frame_form, width=35)
        self.entry_titulo.grid(row=0, column=1, padx=5, pady=5)

        # Frame para la carga de imagen
        frame_imagen = tk.Frame(frame_form)
        frame_imagen.grid(row=1, column=0, columnspan=2, padx=5, pady=5, sticky="ew")
        
        tk.Label(frame_imagen, text="Imagen:", font=("Arial", 10, "bold")).grid(row=0, column=0, sticky="e", padx=5, pady=5)
        
        frame_imagen_botones = tk.Frame(frame_imagen)
        frame_imagen_botones.grid(row=0, column=1, padx=5, pady=5)
        
        self.entry_imagen = tk.Entry(frame_imagen_botones, width=25)
        self.entry_imagen.grid(row=0, column=0, padx=5)
        
        btn_cargar_imagen = tk.Button(frame_imagen_botones, text="Cargar Imagen", font=("Arial", 9),
                                      bg="#3498DB", fg="white", command=self.cargar_imagen_temporal)
        btn_cargar_imagen.grid(row=0, column=1, padx=5)

        # Vista previa de imagen
        frame_preview = tk.LabelFrame(self.root, text="Vista Previa de Imagen", padx=10, pady=5)
        frame_preview.pack(pady=10, padx=20)
        
        self.label_imagen_preview = tk.Label(frame_preview, text="No hay imagen cargada", 
                                             font=("Arial", 9), fg="gray")
        self.label_imagen_preview.pack(pady=10)

        tk.Label(frame_form, text="Explicación:", font=("Arial", 10, "bold")).grid(row=2, column=0, sticky="ne", padx=5, pady=5)
        self.text_descripcion = tk.Text(frame_form, width=35, height=4, font=("Arial", 9))
        self.text_descripcion.grid(row=2, column=1, padx=5, pady=5)

        # Botones
        btn_guardar = tk.Button(self.root, text="GUARDAR Y APRENDER", font=("Arial", 11, "bold"), bg="#2ECC71", fg="white",
                                command=self.guardar_conocimiento)
        btn_guardar.pack(pady=15)

        btn_inicio = tk.Button(self.root, text="Cancelar / Regresar", font=("Arial", 10), fg="red",
                               command=self.mostrar_menu_principal)
        btn_inicio.pack(pady=5)

    def cargar_imagen_temporal(self):
        """Abre un diálogo para seleccionar una imagen y la muestra en vista previa"""
        # Tipos de archivos de imagen soportados
        tipos_archivo = [
            ("Archivos de imagen", "*.png *.jpg *.jpeg *.gif *.bmp *.tiff"),
            ("Todos los archivos", "*.*")
        ]
        
        ruta_seleccionada = filedialog.askopenfilename(
            title="Seleccionar Imagen",
            filetypes=tipos_archivo
        )
        
        if ruta_seleccionada:
            try:
                # Guardar la ruta temporal
                self.ruta_imagen_temporal = ruta_seleccionada
                
                # Extraer solo el nombre del archivo
                nombre_archivo = os.path.basename(ruta_seleccionada)
                self.entry_imagen.delete(0, tk.END)
                self.entry_imagen.insert(0, nombre_archivo)
                
                # Mostrar vista previa
                self.mostrar_vista_previa(ruta_seleccionada)
                
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo cargar la imagen: {str(e)}")
    
    def mostrar_vista_previa(self, ruta_imagen):
        """Muestra una vista previa de la imagen seleccionada"""
        try:
            # Cargar la imagen
            imagen_original = Image.open(ruta_imagen)
            # Redimensionar manteniendo la proporción (máximo 300x200)
            imagen_original.thumbnail((300, 200), Image.Resampling.LANCZOS)
            imagen_tk = ImageTk.PhotoImage(imagen_original)
            
            # Label de vista previa
            if self.label_imagen_preview:
                self.label_imagen_preview.config(image=imagen_tk, text="", width=0, height=0)
                self.label_imagen_preview.image = imagen_tk  # Mantener referencia
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo mostrar la vista previa: {str(e)}")
            if self.label_imagen_preview:
                self.label_imagen_preview.config(image="", text=f"Error al cargar imagen", width=0, height=0)

    def guardar_conocimiento(self):
        titulo = self.entry_titulo.get()
        nombre_img = self.entry_imagen.get()
        desc = self.text_descripcion.get("1.0", tk.END).strip()

        if not titulo or not nombre_img or not desc:
            messagebox.showwarning("Datos incompletos", "Por favor llena todos los campos para enseñar al sistema.")
            return

        # Si hay una imagen temporal cargada, copiarla a la carpeta img
        nombre_archivo_final = nombre_img
        if self.ruta_imagen_temporal:
            try:
                # Asegurar que la carpeta img existe
                carpeta_img = "img"
                if not os.path.exists(carpeta_img):
                    os.makedirs(carpeta_img)
                
                # Ruta destino en la carpeta img
                ruta_destino = os.path.join(carpeta_img, nombre_img)
                
                # Copiar la imagen temporal a la carpeta img
                shutil.copy2(self.ruta_imagen_temporal, ruta_destino)
                nombre_archivo_final = nombre_img
                
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo copiar la imagen: {str(e)}\nLa información se guardará sin la imagen.")
                # Continuar sin la imagen copiada

        # Agregar a la base de conocimiento en memoria (tiempo de ejecución)
        nuevo_hecho = {
            "criterios": self.respuestas_usuario.copy(), # Las respuestas que llevaron aquí
            "imagen": nombre_archivo_final,
            "explicacion": desc,
            "titulo": titulo
        }
        
        self.base_conocimiento.append(nuevo_hecho)
        
        # Guardar la base de conocimientos actualizada en el archivo JSON
        self.guardar_base_conocimiento()
        
        messagebox.showinfo("Aprendizaje Exitoso", 
                          f"¡Gracias! El sistema ha aprendido esta nueva regla\n"
                          f"Si vuelves a consultar con estas opciones, dará esta respuesta.\n\n"
                          f"Reglas aprendidas: {len(self.base_conocimiento)}")
        
        # Limpiar la ruta temporal
        self.ruta_imagen_temporal = None
        self.mostrar_menu_principal()

# --- EJECUCIÓN ---
if __name__ == "__main__":
    root = tk.Tk()
    app = SistemaExpertoGUI(root)
    root.mainloop()