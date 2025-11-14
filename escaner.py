import tkinter as tk
from tkinter import ttk
import nmap

class escaneo_de_red:
    def __init__(self, root):
        self.root = root
        self.root.title("Escaneo de Red")

        #! manejar el estado de cada IP
        self.dispositivos = {}  

        #! scanner de nmap
        self.scanner = nmap.PortScanner()

        #! red de entrada
        tk.Label(root, text="(ejemplo: 192.168.0.0/24)").pack()
        self.red_input = tk.Entry(root)
        self.red_input.insert(0, "192.168.0.0/24")
        self.red_input.pack()

        tk.Label(root, text="ip activas en color verde", fg="green").pack(pady=5)
        tk.Label(root, text="ip inactivas en color gris", fg="gray").pack(pady=5)


        tk.Button(root, text="Escanear", command=self.escaneo).pack(pady=5)

        columnas = ("IP", "Nombre", "MAC")
        self.tree = ttk.Treeview(root, columns=columnas, show="headings")
        for col in columnas:
            self.tree.heading(col, text=col)
        self.tree.pack(fill="both", expand=True)

        #! funcion de escaneo

    def escaneo(self):
        red = self.red_input.get()

        print(f"Escaneando {red}...")

        self.scanner.scan(hosts=red, arguments="-sn")

        dispositivos_activos = set(self.scanner.all_hosts())
        print(dispositivos_activos)

        #! revisar resultados
        for dispositivo in dispositivos_activos:
            mac = self.scanner[dispositivo]["addresses"].get("mac", "Sin identificar")
            nombre_dispositivo = self.scanner[dispositivo].hostname()

            if dispositivo not in self.dispositivos:
                self.dispositivos[dispositivo] = {"estado": "activo", "marcador": 0}
            else:
                self.dispositivos[dispositivo]["estado"] = "activo"
                self.dispositivos[dispositivo]["marcador"] = 0

        #! verificar si estan activos
        for ip in list(self.dispositivos.keys()): 
            if ip not in dispositivos_activos:
                self.dispositivos[ip]["marcador"] += 1
                if self.dispositivos[ip]["marcador"] == 1:
                    self.dispositivos[ip]["estado"] = "inactivo"
                elif self.dispositivos[ip]["marcador"] >= 2:
                    del self.dispositivos[ip]  

        self.crear_tabla()

    #! funcion para crear la tabla con la informacion
    def crear_tabla(self):

        for fila in self.tree.get_children():
            self.tree.delete(fila)

        for ip, info in self.dispositivos.items(): 
            estado = info["estado"]

            if estado == "activo":
                color = "green"
            elif estado == "inactivo":
                color = "gray"
            else:
                color = "black"

            nombre_dispositivo = self.scanner[ip].hostname() if ip in self.scanner.all_hosts() else "Desconocido"
            mac = self.scanner[ip]["addresses"].get("mac", "Desconocida") if ip in self.scanner.all_hosts() else "No Disponible"


            self.tree.insert("", tk.END, values=(ip, nombre_dispositivo, mac), tags=(color))


        self.tree.tag_configure("green", background="#6cff67")
        self.tree.tag_configure("gray", background="#b4b4b4")


root = tk.Tk()
app = escaneo_de_red(root)
root.mainloop()
