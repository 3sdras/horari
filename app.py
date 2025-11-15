# app.py
import customtkinter as ctk
import threading
import queue
import json
from logica_horario import gerar_horario_escolar

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Gerador de Horários")
        self.geometry("900x700")
        ctk.set_appearance_mode("dark")

        self.resultado_queue = queue.Queue()

        input_frame = ctk.CTkFrame(self)
        input_frame.pack(pady=10, padx=20, fill="x")
        input_label = ctk.CTkLabel(input_frame, text="Cole os dados de entrada (em formato JSON) aqui:")
        input_label.pack(padx=10, pady=(10, 5))
        self.input_textbox = ctk.CTkTextbox(input_frame, height=400) # Aumentamos a altura
        self.input_textbox.pack(padx=10, pady=5, fill="x")

        self.generate_button = ctk.CTkButton(self, text="Gerar Horário", command=self.iniciar_geracao_horario)
        self.generate_button.pack(pady=10, padx=20)

        output_frame = ctk.CTkFrame(self)
        output_frame.pack(pady=10, padx=20, fill="both", expand=True)
        output_label = ctk.CTkLabel(output_frame, text="Resultado:")
        output_label.pack(padx=10, pady=(10, 5))
        
        mono_font = ctk.CTkFont(family="Courier", size=14)
        self.result_textbox = ctk.CTkTextbox(output_frame, font=mono_font)
        self.result_textbox.pack(padx=10, pady=5, fill="both", expand=True)

        self.preencher_exemplo_json()

    def preencher_exemplo_json(self):
        exemplo = {
            "professores": ["Prof. João", "Prof. Maria", "Prof. Carlos"],
            "disciplinas": ["Mat A", "Fis A", "Qui A", "Hist B"],
            "dias": ["Segunda", "Terca", "Quarta", "Quinta", "Sexta"],
            "horarios": ["07:30-09:10", "09:30-11:10", "13:30-15:10"],
            "disciplina_turma": {
                "Mat A": "Turma 1", "Fis A": "Turma 1",
                "Qui A": "Turma 2", "Hist B": "Turma 2"
            },
            "restricoes": {
                "aulas_por_semana": {
                    "Mat A": 2, "Fis A": 3, "Qui A": 1, "Hist B": 1
                },
                "professores_habilitados": {
                    "Prof. João": ["Mat A", "Fis A"],
                    "Prof. Maria": ["Qui A", "Fis A"],
                    "Prof. Carlos": ["Hist B"]
                },
                "otimizacoes": {
                    "penalidade_janela_professor": 5,
                    "preferencias_turno_professores": [],
                    "penalidade_dias_consecutivos": 20,
                    "balanceamento_carga_cognitiva": {
                        "disciplinas_dificeis": ["Mat A", "Fis A"],
                        "max_dificeis_por_dia": 1,
                        "penalidade": 50
                    },
                    "preferencias_horario_disciplinas": [
                        {
                            "disciplina": "Fis A",
                            "horarios_preferidos": ["07:30-09:10"],
                            "penalidade": 5
                        }
                    ]
                }
            }
        }
        json_formatado = json.dumps(exemplo, indent=4, ensure_ascii=False)
        self.input_textbox.insert("0.0", json_formatado)

    def iniciar_geracao_horario(self):
        self.generate_button.configure(state="disabled", text="Processando...")
        thread = threading.Thread(target=self.worker_gerar_horario)
        thread.start()
        self.after(100, self.verificar_resultado_thread)

    def worker_gerar_horario(self):
        try:
            dados_json_str = self.input_textbox.get("1.0", "end")
            dados = json.loads(dados_json_str)
            resultado = gerar_horario_escolar(dados)
            self.resultado_queue.put(resultado)
        except Exception as e:
            error_message = f"Erro ao processar os dados:\n\n{e}"
            self.resultado_queue.put(error_message)
        
    def verificar_resultado_thread(self):
        try:
            resultado = self.resultado_queue.get_nowait()
            self.result_textbox.delete("1.0", "end")
            self.result_textbox.insert("1.0", resultado)
            self.generate_button.configure(state="normal", text="Gerar Horário")
        except queue.Empty:
            self.after(100, self.verificar_resultado_thread)

if __name__ == "__main__":
    app = App()
    app.mainloop()
