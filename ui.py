import json
import os
import re
import traceback
import tkinter as tk
from tkinter import messagebox, scrolledtext, ttk

from processor import run_process, get_base_dir, get_data_dir


class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Multitareas UNM")

        self.root.geometry("1100x650")
        self.root.minsize(900, 520)
        self.root.aspect(900, 520, 900, 520)

        self.current_frame = None
        self.content_frame = None
        self.log_box = None
        self.current_factory = None

        self.catalog_dir = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "files",
            "directory"
        )

        self.inter_subject_template_var = tk.StringVar()
        self.inter_subject_final_var = tk.StringVar()
        self.inter_para_var = tk.StringVar()
        self.inter_cc_var = tk.StringVar()
        self.inter_cco_var = tk.StringVar()
        self.inter_responsable_var = tk.StringVar()

        self.plaza_gye_var = tk.BooleanVar(value=False)
        self.plaza_uio_var = tk.BooleanVar(value=False)
        self.plaza_asiauto_var = tk.BooleanVar(value=False)

        self.asunto_combo = None
        self.responsable_combo = None
        self.mensaje_text = None
        self.preview_html = ""

        self.plantillas_cache = []
        self.responsables_cache = []

        self.show_home()

    # =========================================================
    # BASE
    # =========================================================

    def clear_frame(self):
        if self.current_frame is not None:
            self.current_frame.destroy()

    def set_frame(self):
        self.clear_frame()
        self.current_frame = tk.Frame(self.root, bg="white")
        self.current_frame.pack(fill="both", expand=True)
        return self.current_frame

    def clear_content(self):
        if self.content_frame is not None:
            for widget in self.content_frame.winfo_children():
                widget.destroy()
        self.log_box = None

    # =========================================================
    # HOME
    # =========================================================

    def show_home(self):
        frame = self.set_frame()

        outer = tk.Frame(frame, bg="white")
        outer.pack(fill="both", expand=True)

        outer.grid_rowconfigure(0, weight=1)
        outer.grid_columnconfigure(0, weight=1)

        container = tk.Frame(outer, bg="white", padx=30, pady=30)
        container.grid(row=0, column=0, sticky="nsew")

        container.grid_rowconfigure(0, weight=1)
        container.grid_rowconfigure(1, weight=0)
        container.grid_rowconfigure(2, weight=0)
        container.grid_rowconfigure(3, weight=0)
        container.grid_rowconfigure(4, weight=0)
        container.grid_rowconfigure(5, weight=1)
        container.grid_columnconfigure(0, weight=1)

        tk.Label(
            container,
            text="Multitareas UNM",
            bg="white",
            font=("Arial", 22, "bold")
        ).grid(row=1, column=0, pady=(0, 25))

        buttons_box = tk.Frame(container, bg="white")
        buttons_box.grid(row=2, column=0)

        tk.Button(
            buttons_box,
            text="Garantía",
            width=28,
            height=2,
            command=lambda: self.show_factory("Garantía")
        ).pack(pady=8)

        tk.Button(
            buttons_box,
            text="Seminuevos",
            width=28,
            height=2,
            command=lambda: self.show_factory("Seminuevos")
        ).pack(pady=8)

        tk.Button(
            buttons_box,
            text="Ejecuciones",
            width=28,
            height=2,
            command=lambda: self.show_factory("Ejecuciones")
        ).pack(pady=8)

        tk.Button(
            buttons_box,
            text="Coordinación",
            width=24,
            height=1,
            command=lambda: self.show_factory("Coordinación")
        ).pack(pady=8)

    # =========================================================
    # FACTORY LAYOUT
    # =========================================================

    def show_factory(self, factory_name):
        self.current_factory = factory_name
        frame = self.set_frame()

        frame.grid_rowconfigure(1, weight=1)
        frame.grid_columnconfigure(1, weight=1)

        header = tk.Frame(frame, bg="#0b2d5c", height=64)
        header.grid(row=0, column=0, columnspan=2, sticky="ew")
        header.grid_propagate(False)

        tk.Label(
            header,
            text=f"Multitareas UNM - {factory_name}",
            fg="white",
            bg="#0b2d5c",
            font=("Arial", 18, "bold")
        ).pack(side="left", padx=20, pady=12)

        sidebar = tk.Frame(frame, bg="#dde3ee", width=260)
        sidebar.grid(row=1, column=0, sticky="ns")
        sidebar.grid_propagate(False)

        sidebar.grid_rowconfigure(999, weight=1)
        sidebar.grid_columnconfigure(0, weight=1)

        self.content_frame = tk.Frame(frame, bg="white", padx=16, pady=16)
        self.content_frame.grid(row=1, column=1, sticky="nsew")
        self.content_frame.grid_rowconfigure(0, weight=1)
        self.content_frame.grid_columnconfigure(0, weight=1)

        tk.Label(
            sidebar,
            text="Secciones",
            bg="#dde3ee",
            font=("Arial", 14, "bold")
        ).grid(row=0, column=0, sticky="w", padx=18, pady=(20, 10))

        row_idx = 1

        if factory_name == "Garantía":
            tk.Button(
                sidebar,
                text="Gestor documentos - Impresión",
                anchor="w",
                command=self.show_garantia_gestor_documentos
            ).grid(row=row_idx, column=0, sticky="ew", padx=15, pady=6)
            row_idx += 1

        elif factory_name == "Seminuevos":
            tk.Button(
                sidebar,
                text="Inicio",
                anchor="w",
                command=lambda: self.show_placeholder_section("Seminuevos")
            ).grid(row=row_idx, column=0, sticky="ew", padx=15, pady=6)
            row_idx += 1

        elif factory_name == "Ejecuciones":
            tk.Button(
                sidebar,
                text="Inicio",
                anchor="w",
                command=lambda: self.show_placeholder_section("Ejecuciones")
            ).grid(row=row_idx, column=0, sticky="ew", padx=15, pady=6)
            row_idx += 1

        elif factory_name == "Coordinación":
            tk.Button(
                sidebar,
                text="Correo de Intermitencia",
                anchor="w",
                command=self.show_correo_intermitencias
            ).grid(row=row_idx, column=0, sticky="ew", padx=15, pady=6)
            row_idx += 1

        tk.Button(
            sidebar,
            text="Volver al inicio",
            command=self.show_home
        ).grid(row=1000, column=0, sticky="ew", padx=15, pady=20)

        if factory_name == "Garantía":
            self.show_garantia_welcome()
        elif factory_name == "Coordinación":
            self.show_correo_intermitencias()
        else:
            self.show_placeholder_section(factory_name)

    def show_garantia_welcome(self):
        self.clear_content()

        box = tk.Frame(self.content_frame, bg="white")
        box.grid(row=0, column=0, sticky="nsew")
        box.grid_columnconfigure(0, weight=1)
        box.grid_rowconfigure(2, weight=1)

        tk.Label(
            box,
            text="Garantía",
            bg="white",
            font=("Arial", 18, "bold")
        ).grid(row=0, column=0, sticky="w", pady=(0, 10))

        tk.Label(
            box,
            text="Selecciona una sección en el panel izquierdo.",
            bg="white",
            font=("Arial", 12)
        ).grid(row=1, column=0, sticky="w")

    def show_placeholder_section(self, section_name):
        self.clear_content()

        box = tk.Frame(self.content_frame, bg="white")
        box.grid(row=0, column=0, sticky="nsew")
        box.grid_columnconfigure(0, weight=1)
        box.grid_rowconfigure(2, weight=1)

        tk.Label(
            box,
            text=section_name,
            bg="white",
            font=("Arial", 18, "bold")
        ).grid(row=0, column=0, sticky="w", pady=(0, 10))

        tk.Label(
            box,
            text="Sin tareas disponibles por el momento.",
            bg="white",
            font=("Arial", 12)
        ).grid(row=1, column=0, sticky="w")

    # =========================================================
    # GARANTIA
    # =========================================================

    def show_garantia_gestor_documentos(self):
        self.clear_content()

        root = tk.Frame(self.content_frame, bg="white")
        root.grid(row=0, column=0, sticky="nsew")
        root.grid_columnconfigure(0, weight=1)
        root.grid_rowconfigure(4, weight=1)

        tk.Label(
            root,
            text="Garantía",
            bg="white",
            font=("Arial", 18, "bold")
        ).grid(row=0, column=0, sticky="w")

        tk.Label(
            root,
            text="Gestor documentos - Impresión",
            bg="white",
            font=("Arial", 13, "bold")
        ).grid(row=1, column=0, sticky="w", pady=(8, 12))

        buttons = tk.Frame(root, bg="white")
        buttons.grid(row=2, column=0, sticky="w", pady=(0, 10))

        tk.Button(
            buttons,
            text="Procesar",
            width=18,
            height=2,
            command=self.run
        ).pack(side="left")

        tk.Button(
            buttons,
            text="Volver",
            width=18,
            height=2,
            command=self.show_garantia_welcome
        ).pack(side="left", padx=10)

        tk.Label(
            root,
            text="Procesos:",
            bg="white",
            font=("Arial", 11, "bold")
        ).grid(row=3, column=0, sticky="w", pady=(10, 5))

        self.log_box = scrolledtext.ScrolledText(root, wrap="word")
        self.log_box.grid(row=4, column=0, sticky="nsew")

        self.log(f"Carpeta base: {get_base_dir()}")
        self.log(f"Carpeta DATOS: {get_data_dir()}")

    def log(self, msg):
        if self.log_box is not None:
            self.log_box.insert("end", msg + "\n")
            self.log_box.see("end")
            self.root.update_idletasks()

    def run(self):
        try:
            self.log("=" * 80)
            self.log("INICIO PROCESAR")
            run_process(get_base_dir(), self.log)
            self.log("FIN PROCESAR")
            self.log("=" * 80)
            messagebox.showinfo("Correcto", "Proceso finalizado")
        except Exception as e:
            self.log("ERROR EN PROCESAR")
            self.log(str(e))
            self.log(traceback.format_exc())
            messagebox.showerror("Error", str(e))

    # =========================================================
    # JSON
    # =========================================================

    def cargar_json(self, nombre_archivo):
        ruta = os.path.join(self.catalog_dir, nombre_archivo)

        if not os.path.exists(ruta):
            raise FileNotFoundError(f"No se encontró el archivo:\n{ruta}")

        try:
            with open(ruta, "r", encoding="utf-8") as archivo:
                return json.load(archivo)
        except json.JSONDecodeError as e:
            raise ValueError(
                f"Error en el archivo JSON:\n{ruta}\n\n"
                f"Línea: {e.lineno}\n"
                f"Columna: {e.colno}\n"
                f"Detalle: {e.msg}"
            )

    def cargar_plantillas_correo(self):
        data = self.cargar_json("plantillas_correo.json")
        return data.get("plantillas_correo", [])

    def cargar_destinatarios(self):
        return self.cargar_json("destinatarios_intermitencias.json")

    def cargar_responsables(self):
        data = self.cargar_json("responsables_plaza.json")

        if "responsables_plaza" in data:
            return data.get("responsables_plaza", [])

        responsables = []

        for item in data.get("apoderados", []):
            responsables.append({
                "responsable": item.get("nombre", ""),
                "plaza": item.get("plaza", ""),
                "tipo": "apoderado",
                "activo": item.get("activo", True)
            })

        for item in data.get("notarias", []):
            responsables.append({
                "responsable": item.get("nombre", ""),
                "plaza": item.get("plaza", ""),
                "tipo": "notaria",
                "activo": item.get("activo", True)
            })

        return responsables

    def obtener_firma_html(self):
        data = self.cargar_json("plantillas_correo.json")
        firma = data.get("firma", {})
        if isinstance(firma, dict):
            return firma.get("html", "")
        return ""

    # =========================================================
    # INTERMITENCIAS
    # =========================================================

    def show_correo_intermitencias(self):
        self.clear_content()

        try:
            self.plantillas_cache = self.cargar_plantillas_correo()
            self.responsables_cache = self.cargar_responsables()
        except Exception as e:
            messagebox.showerror("Error al cargar catálogos", str(e))
            return

        self.inter_subject_template_var.set("")
        self.inter_subject_final_var.set("")
        self.inter_para_var.set("")
        self.inter_cc_var.set("")
        self.inter_cco_var.set("")
        self.inter_responsable_var.set("")
        self.plaza_gye_var.set(False)
        self.plaza_uio_var.set(False)
        self.plaza_asiauto_var.set(False)
        self.preview_html = ""

        root = tk.Frame(self.content_frame, bg="white")
        root.grid(row=0, column=0, sticky="nsew")
        root.grid_rowconfigure(1, weight=1)
        root.grid_columnconfigure(0, weight=1)

        header = tk.Frame(root, bg="#031F40", height=38)
        header.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        header.grid_propagate(False)

        tk.Label(
            header,
            text="NOTIFICACIÓN DE INTERMITENCIAS",
            bg="#031F40",
            fg="white",
            font=("Arial", 14, "bold")
        ).pack(side="left", padx=12, pady=6)

        main = tk.Frame(root, bg="white")
        main.grid(row=1, column=0, sticky="nsew")
        main.grid_rowconfigure(0, weight=1)
        main.grid_columnconfigure(0, weight=1)
        main.grid_columnconfigure(1, weight=0)

        form = tk.Frame(main, bg="white")
        form.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        form.grid_columnconfigure(1, weight=1)
        form.grid_rowconfigure(5, weight=1)

        right = tk.Frame(main, bg="white", width=220)
        right.grid(row=0, column=1, sticky="ns")
        right.grid_propagate(False)
        right.grid_columnconfigure(0, weight=1)
        right.grid_rowconfigure(10, weight=1)

        self._fila_form(form, "Asunto:", 0)
        asuntos = sorted([
            p.get("asunto", "")
            for p in self.plantillas_cache
            if p.get("activo", True)
        ])
        self.asunto_combo = ttk.Combobox(
            form,
            textvariable=self.inter_subject_template_var,
            values=asuntos,
            state="readonly"
        )
        self.asunto_combo.grid(row=0, column=1, sticky="ew", pady=4)
        self.asunto_combo.bind("<<ComboboxSelected>>", self.on_asunto_change)

        self._fila_form(form, "Para:", 1)
        tk.Entry(
            form,
            textvariable=self.inter_para_var
        ).grid(row=1, column=1, sticky="ew", pady=4)

        self._fila_form(form, "CC:", 2)
        tk.Entry(
            form,
            textvariable=self.inter_cc_var,
            state="readonly",
            readonlybackground="white"
        ).grid(row=2, column=1, sticky="ew", pady=4)

        self._fila_form(form, "CCO:", 3)
        tk.Entry(
            form,
            textvariable=self.inter_cco_var,
            state="readonly",
            readonlybackground="white"
        ).grid(row=3, column=1, sticky="ew", pady=4)

        self._fila_form(form, "Apoderado/Notaría:", 4)
        responsables = sorted([
            r.get("responsable", "")
            for r in self.responsables_cache
            if r.get("activo", True)
        ])
        self.responsable_combo = ttk.Combobox(
            form,
            textvariable=self.inter_responsable_var,
            values=responsables,
            state="readonly"
        )
        self.responsable_combo.grid(row=4, column=1, sticky="ew", pady=4)
        self.responsable_combo.bind("<<ComboboxSelected>>", self.on_responsable_change)

        self._fila_form(form, "Mensaje:", 5)
        self.mensaje_text = scrolledtext.ScrolledText(
            form,
            wrap="word"
        )
        self.mensaje_text.grid(row=5, column=1, sticky="nsew", pady=4)

        plazas_box = tk.LabelFrame(
            right,
            text="Plazas",
            bg="white",
            font=("Arial", 10, "bold"),
            padx=10,
            pady=10
        )
        plazas_box.grid(row=0, column=0, sticky="ew")

        tk.Checkbutton(
            plazas_box,
            text="Guayaquil",
            variable=self.plaza_gye_var,
            bg="white"
        ).pack(anchor="w", pady=2)

        tk.Checkbutton(
            plazas_box,
            text="Quito",
            variable=self.plaza_uio_var,
            bg="white"
        ).pack(anchor="w", pady=2)

        tk.Checkbutton(
            plazas_box,
            text="Enc Asiauto",
            variable=self.plaza_asiauto_var,
            bg="white"
        ).pack(anchor="w", pady=2)

        tk.Button(
            right,
            text="Aplicar",
            bg="#031F40",
            fg="white",
            command=self.aplicar_intermitencia
        ).grid(row=1, column=0, sticky="ew", pady=(12, 6))

        tk.Button(
            right,
            text="Limpiar",
            bg="#357ABD",
            fg="white",
            command=self.limpiar_intermitencia
        ).grid(row=2, column=0, sticky="ew", pady=6)

        tk.Button(
            right,
            text="Enviar",
            bg="#031F40",
            fg="white",
            command=self.enviar_correo_intermitencia
        ).grid(row=11, column=0, sticky="ew", pady=(10, 0))

    def _fila_form(self, parent, texto, fila):
        tk.Label(
            parent,
            text=texto,
            bg="white",
            font=("Arial", 10, "bold")
        ).grid(row=fila, column=0, sticky="nw", padx=(0, 10), pady=7)

    def buscar_plantilla_por_asunto(self, asunto):
        for plantilla in self.plantillas_cache:
            if plantilla.get("asunto") == asunto and plantilla.get("activo", True):
                return plantilla
        return None

    def buscar_responsable(self, nombre):
        for item in self.responsables_cache:
            if item.get("responsable") == nombre and item.get("activo", True):
                return item
        return None

    def renderizar_template(self, texto, valores):
        if not texto:
            return ""
        for clave, valor in valores.items():
            texto = texto.replace("{" + clave + "}", str(valor))
        return texto

    def construir_html_final(self, cuerpo_html, firma_html):
        estilo = (
            "font-family: Montserrat, Arial, sans-serif; "
            "font-size: 11pt; "
            "color: #031F40;"
        )
        return f'<div style="{estilo}">{cuerpo_html}<br><br>{firma_html}</div>'

    def html_a_texto_simple(self, html_texto):
        texto = html_texto
        reemplazos = {
            "<br>": "\n",
            "<br/>": "\n",
            "<br />": "\n",
            "</p>": "\n\n",
            "<p>": "",
            "<strong>": "",
            "</strong>": "",
            "&nbsp;": " "
        }
        for buscar, reemplazar in reemplazos.items():
            texto = texto.replace(buscar, reemplazar)

        texto = re.sub(r"<[^>]+>", "", texto)
        return texto.strip()

    def on_asunto_change(self, event=None):
        self.actualizar_mensaje_desde_plantilla()

    def on_responsable_change(self, event=None):
        self.actualizar_mensaje_desde_plantilla()

    def actualizar_mensaje_desde_plantilla(self):
        asunto_template = self.inter_subject_template_var.get().strip()
        plantilla = self.buscar_plantilla_por_asunto(asunto_template)

        if not plantilla:
            self.inter_subject_final_var.set("")
            return

        responsable_nombre = self.inter_responsable_var.get().strip()
        responsable_data = self.buscar_responsable(responsable_nombre) if responsable_nombre else None

        valores = {
            "responsable": responsable_data.get("responsable", "") if responsable_data else "",
            "plaza": responsable_data.get("plaza", "") if responsable_data else ""
        }

        asunto_final = self.renderizar_template(plantilla.get("asunto", ""), valores)
        cuerpo_render = self.renderizar_template(plantilla.get("mensaje_html", ""), valores)
        firma_html = self.obtener_firma_html()

        html_final = self.construir_html_final(cuerpo_render, firma_html)
        self.preview_html = html_final
        self.inter_subject_final_var.set(asunto_final)

        if self.mensaje_text is not None:
            self.mensaje_text.delete("1.0", "end")
            self.mensaje_text.insert("1.0", self.html_a_texto_simple(html_final))

    def obtener_correos_grupo(self, data, grupo_path):
        ref = data
        for key in grupo_path:
            ref = ref.get(key, {})

        correos = []
        if isinstance(ref, list):
            for item in ref:
                correo = item.get("correo", "").strip()
                if correo and item.get("activo", True):
                    correos.append(correo)
        return correos

    def aplicar_intermitencia(self):
        try:
            data = self.cargar_destinatarios()
        except Exception as e:
            messagebox.showerror("Error al cargar destinatarios", str(e))
            return

        cc = []
        cco = []

        if self.plaza_gye_var.get():
            cc.extend(self.obtener_correos_grupo(data, ["beneficiarios", "unmbogye"]))
            cco.extend(self.obtener_correos_grupo(data, ["beneficiarios", "gye"]))

        if self.plaza_uio_var.get():
            cc.extend(self.obtener_correos_grupo(data, ["beneficiarios", "unmbouio"]))
            cco.extend(self.obtener_correos_grupo(data, ["beneficiarios", "uio"]))

        if self.plaza_asiauto_var.get():
            cc.extend(self.obtener_correos_grupo(data, ["beneficiarios", "enc_asiauto"]))

        self.inter_cc_var.set("; ".join(sorted(set(cc))))
        self.inter_cco_var.set("; ".join(sorted(set(cco))))

        self.actualizar_mensaje_desde_plantilla()

    def limpiar_intermitencia(self):
        self.inter_subject_template_var.set("")
        self.inter_subject_final_var.set("")
        self.inter_para_var.set("")
        self.inter_cc_var.set("")
        self.inter_cco_var.set("")
        self.inter_responsable_var.set("")
        self.plaza_gye_var.set(False)
        self.plaza_uio_var.set(False)
        self.plaza_asiauto_var.set(False)
        self.preview_html = ""

        if self.mensaje_text is not None:
            self.mensaje_text.delete("1.0", "end")

    def enviar_correo_intermitencia(self):
        asunto = self.inter_subject_final_var.get().strip()
        para = self.inter_para_var.get().strip()
        cc = self.inter_cc_var.get().strip()
        cco = self.inter_cco_var.get().strip()

        if not self.inter_subject_template_var.get().strip():
            messagebox.showwarning("Validación", "Debes seleccionar un asunto.")
            return

        if not asunto:
            self.actualizar_mensaje_desde_plantilla()
            asunto = self.inter_subject_final_var.get().strip()

        if not asunto:
            messagebox.showwarning("Validación", "No se pudo construir el asunto final.")
            return

        if not self.preview_html:
            self.actualizar_mensaje_desde_plantilla()

        if not self.preview_html:
            messagebox.showwarning("Validación", "No se pudo construir el mensaje HTML.")
            return

        try:
            import win32com.client  # type: ignore
        except ImportError:
            messagebox.showerror(
                "Error",
                "No está instalado pywin32.\nInstálalo con:\npip install pywin32"
            )
            return

        try:
            outlook = win32com.client.Dispatch("Outlook.Application")
            mail = outlook.CreateItem(0)

            mail.To = para
            mail.CC = cc
            mail.BCC = cco
            mail.Subject = asunto
            mail.HTMLBody = self.preview_html

            mail.Display()
            messagebox.showinfo("Correcto", "Correo generado en Outlook.")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo generar el correo:\n{e}")