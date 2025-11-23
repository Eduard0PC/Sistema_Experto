import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import os

class SistemaExpertoGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema Experto - Fotografía")
        self.root.geometry("550x600")
        
        # Variables de estado
        self.respuestas_usuario = []
        self.indice_pregunta = 0
        self.resultado_encontrado = None # Aquí guardaremos el objeto si hay match

        # --- 1. BASE DE CONOCIMIENTO (Simulación) ---
        # Aquí guardamos las reglas existentes. 
        # "criterios" debe coincidir en orden con las preguntas.
        # Ejemplo precargado (Rama 1 del PDF):
        self.base_conocimiento = [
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

    def limpiar_ventana(self):
        """Elimina todos los widgets de la ventana actual"""
        for widget in self.root.winfo_children():
            widget.destroy()

    # --- PANTALLA 1: MENÚ PRINCIPAL ---
    def mostrar_menu_principal(self):
        self.limpiar_ventana()
        
        tk.Label(self.root, text="SISTEMA EXPERTO DE FOTOGRAFÍA", font=("Arial", 16, "bold"), pady=20).pack()
        tk.Label(self.root, text="Bienvenido", font=("Arial", 12)).pack(pady=10)

        # Solo un botón como pediste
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
        tk.Label(self.root, text="NO SE ENCONTRÓ COINCIDENCIA", font=("Arial", 16, "bold"), fg="#D35400").pack(pady=10)
        
        msg = "El sistema no conoce una respuesta para esta combinación de opciones.\nPor favor, ayúdanos a aprender ingresando el resultado correcto."
        tk.Label(self.root, text=msg, font=("Arial", 10), wraplength=400, justify="center").pack(pady=5)

        # Mostrar el camino que llevó aquí (feedback visual)
        frame_resumen = tk.LabelFrame(self.root, text="Tus respuestas", padx=10, pady=5)
        frame_resumen.pack(pady=10, fill="x", padx=20)
        lbl_resumen = tk.Label(frame_resumen, text=" > ".join(self.respuestas_usuario), 
                               font=("Arial", 8), wraplength=450, fg="gray")
        lbl_resumen.pack()

        # Formulario
        frame_form = tk.Frame(self.root)
        frame_form.pack(pady=10)

        tk.Label(frame_form, text="Título/Nombre:", font=("Arial", 10, "bold")).grid(row=0, column=0, sticky="e", padx=5, pady=5)
        self.entry_titulo = tk.Entry(frame_form, width=30)
        self.entry_titulo.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(frame_form, text="Nombre archivo Imagen:", font=("Arial", 10, "bold")).grid(row=1, column=0, sticky="e", padx=5, pady=5)
        self.entry_imagen = tk.Entry(frame_form, width=30)
        self.entry_imagen.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(frame_form, text="Explicación:", font=("Arial", 10, "bold")).grid(row=2, column=0, sticky="ne", padx=5, pady=5)
        self.text_descripcion = tk.Text(frame_form, width=30, height=4, font=("Arial", 9))
        self.text_descripcion.grid(row=2, column=1, padx=5, pady=5)

        # Botones
        btn_guardar = tk.Button(self.root, text="GUARDAR Y APRENDER", font=("Arial", 11, "bold"), bg="#2ECC71", fg="white",
                                command=self.guardar_conocimiento)
        btn_guardar.pack(pady=15)

        btn_inicio = tk.Button(self.root, text="Cancelar / Regresar", font=("Arial", 10), fg="red",
                               command=self.mostrar_menu_principal)
        btn_inicio.pack(pady=5)

    def guardar_conocimiento(self):
        titulo = self.entry_titulo.get()
        ruta_img = self.entry_imagen.get()
        desc = self.text_descripcion.get("1.0", tk.END).strip()

        if not titulo or not ruta_img or not desc:
            messagebox.showwarning("Datos incompletos", "Por favor llena todos los campos para enseñar al sistema.")
            return

        # Agregar a la base de conocimiento en memoria
        nuevo_hecho = {
            "criterios": self.respuestas_usuario, # Las respuestas que llevaron aquí
            "imagen": ruta_img,
            "explicacion": desc,
            "titulo": titulo
        }
        
        self.base_conocimiento.append(nuevo_hecho)
        
        messagebox.showinfo("Aprendizaje Exitoso", "¡Gracias! El sistema ha aprendido esta nueva regla.\nSi vuelves a consultar con estas opciones, dará esta respuesta.")
        self.mostrar_menu_principal()

# --- EJECUCIÓN ---
if __name__ == "__main__":
    root = tk.Tk()
    app = SistemaExpertoGUI(root)
    root.mainloop()