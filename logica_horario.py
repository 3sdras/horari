# logica_horario.py
from ortools.sat.python import cp_model

def gerar_horario_escolar(dados):
    # --- Extração dos Dados ---
    professores = dados["professores"]
    disciplinas = dados["disciplinas"]
    dias = dados["dias"]
    horarios = dados["horarios"]
    disciplina_turma = dados["disciplina_turma"]
    restricoes = dados["restricoes"]
    aulas_por_semana = restricoes["aulas_por_semana"]
    professores_habilitados = restricoes["professores_habilitados"]
    otimizacoes = restricoes.get("otimizacoes", {})
    
    turmas = sorted(list(set(disciplina_turma.values())))
    modelo = cp_model.CpModel()
    alocacao = {}

    # --- Criação das Variáveis ---
    for p in professores:
        for d in disciplinas:
            if d in professores_habilitados.get(p, []):
                for dia in dias:
                    for h in horarios:
                        alocacao[(p, d, dia, h)] = modelo.NewBoolVar(f'aloc_{p}_{d}_{dia}_{h}')

    # --- REGRAS RÍGIDAS (Continuam as mesmas) ---
    for d, num_aulas in aulas_por_semana.items():
        modelo.Add(sum(alocacao.get((p, d, dia, h)) for p in professores for dia in dias for h in horarios if alocacao.get((p, d, dia, h))) == num_aulas)
    for p in professores:
        for dia in dias:
            for h in horarios:
                modelo.AddAtMostOne(alocacao.get((p, d, dia, h)) for d in disciplinas if alocacao.get((p, d, dia, h)))
    for t in turmas:
        disciplinas_da_turma = [d for d, turma in disciplina_turma.items() if turma == t]
        for dia in dias:
            for h in horarios:
                modelo.AddAtMostOne(alocacao.get((p, d_turma, dia, h)) for p in professores for d_turma in disciplinas_da_turma if alocacao.get((p, d_turma, dia, h)))

    # --- LÓGICA DE OTIMIZAÇÃO (Fases 2 e 3) ---
    custos = []
    
    # O1: Penalidade por alocar professores fora do turno preferido
    prefs_turno = otimizacoes.get("preferencias_turno_professores", [])
    for pref in prefs_turno:
        p, penalidade, h_prefs = pref["professor"], pref["penalidade"], pref["horarios_preferidos"]
        for d in disciplinas:
            if d in professores_habilitados.get(p, []):
                for dia in dias:
                    for h in horarios:
                        if h not in h_prefs:
                            custos.append(alocacao[(p, d, dia, h)] * penalidade)

    # O2: Penalidade por "janelas" no horário dos professores
    penalidade_janela = otimizacoes.get("penalidade_janela_professor", 0)
    if penalidade_janela > 0:
        for p in professores:
            for dia in dias:
                for i in range(len(horarios) - 1):
                    h1, h2 = horarios[i], horarios[i+1]
                    trabalha_h1 = modelo.NewBoolVar('')
                    trabalha_h2 = modelo.NewBoolVar('')
                    modelo.Add(sum(alocacao.get((p, d, dia, h1)) for d in disciplinas if alocacao.get((p, d, dia, h1))) > 0).OnlyEnforceIf(trabalha_h1)
                    modelo.Add(sum(alocacao.get((p, d, dia, h1)) for d in disciplinas if alocacao.get((p, d, dia, h1))) == 0).OnlyEnforceIf(trabalha_h1.Not())
                    modelo.Add(sum(alocacao.get((p, d, dia, h2)) for d in disciplinas if alocacao.get((p, d, dia, h2))) > 0).OnlyEnforceIf(trabalha_h2)
                    modelo.Add(sum(alocacao.get((p, d, dia, h2)) for d in disciplinas if alocacao.get((p, d, dia, h2))) == 0).OnlyEnforceIf(trabalha_h2.Not())
                    janela = modelo.NewBoolVar('')
                    modelo.AddBoolAnd([trabalha_h1, trabalha_h2.Not()]).OnlyEnforceIf(janela)
                    modelo.AddBoolOr([trabalha_h1.Not(), trabalha_h2]).OnlyEnforceIf(janela.Not())
                    custos.append(janela * penalidade_janela)

    # O3: Penalidade por aulas da mesma disciplina em dias consecutivos
    penalidade_consecutivo = otimizacoes.get("penalidade_dias_consecutivos", 0)
    if penalidade_consecutivo > 0:
        dias_consecutivos = {dias[i]: dias[i+1] for i in range(len(dias) - 1)}
        for d in disciplinas:
            for dia1, dia2 in dias_consecutivos.items():
                aula_dia1 = modelo.NewBoolVar('')
                aula_dia2 = modelo.NewBoolVar('')
                modelo.Add(sum(alocacao.get((p, d, dia1, h)) for p in professores for h in horarios if alocacao.get((p, d, dia1, h))) > 0).OnlyEnforceIf(aula_dia1)
                modelo.Add(sum(alocacao.get((p, d, dia1, h)) for p in professores for h in horarios if alocacao.get((p, d, dia1, h))) == 0).OnlyEnforceIf(aula_dia1.Not())
                modelo.Add(sum(alocacao.get((p, d, dia2, h)) for p in professores for h in horarios if alocacao.get((p, d, dia2, h))) > 0).OnlyEnforceIf(aula_dia2)
                modelo.Add(sum(alocacao.get((p, d, dia2, h)) for p in professores for h in horarios if alocacao.get((p, d, dia2, h))) == 0).OnlyEnforceIf(aula_dia2.Not())
                
                conflito = modelo.NewBoolVar('')
                modelo.AddBoolAnd([aula_dia1, aula_dia2]).OnlyEnforceIf(conflito)
                custos.append(conflito * penalidade_consecutivo)

    # O4: Penalidade por excesso de carga cognitiva
    carga_cognitiva = otimizacoes.get("balanceamento_carga_cognitiva", {})
    if carga_cognitiva:
        d_dificeis = carga_cognitiva["disciplinas_dificeis"]
        max_dificeis = carga_cognitiva["max_dificeis_por_dia"]
        penalidade = carga_cognitiva["penalidade"]
        for t in turmas:
            d_turma = [d for d, turma in disciplina_turma.items() if turma == t]
            d_dificeis_turma = [d for d in d_turma if d in d_dificeis]
            for dia in dias:
                aulas_dificeis_no_dia = sum(alocacao.get((p, d, dia, h)) for p in professores for d in d_dificeis_turma for h in horarios if alocacao.get((p, d, dia, h)))
                excesso = modelo.NewIntVar(0, len(d_dificeis_turma), '')
                modelo.Add(aulas_dificeis_no_dia - max_dificeis <= excesso)
                custos.append(excesso * penalidade)

    # O5: Penalidade por alocar disciplinas fora do horário preferido
    prefs_disciplina = otimizacoes.get("preferencias_horario_disciplinas", [])
    for pref in prefs_disciplina:
        d, penalidade, h_prefs = pref["disciplina"], pref["penalidade"], pref["horarios_preferidos"]
        for p in professores:
            if d in professores_habilitados.get(p, []):
                for dia in dias:
                    for h in horarios:
                        if h not in h_prefs:
                            custos.append(alocacao[(p, d, dia, h)] * penalidade)

    # --- FUNÇÃO OBJETIVO ---
    modelo.Minimize(sum(custos))

    # --- Resolução e Formatação ---
    solver = cp_model.CpSolver()
    status = solver.Solve(modelo)

    if status == cp_model.OPTIMAL or status == cp_model.FEASIBLE:
        pontuacao_final = solver.ObjectiveValue()
        resultado_str = f"Horário Otimizado! (Pontuação de Penalidade: {pontuacao_final})\n"
        resultado_str += "="*80 + "\n\n"
        horario_final = {}
        for dia in dias:
            for h in horarios:
                for p in professores:
                    for d in disciplinas:
                        if alocacao.get((p, d, dia, h)) is not None and solver.Value(alocacao.get((p, d, dia, h))) == 1:
                            turma = disciplina_turma.get(d, 'N/A')
                            horario_final[(dia, h)] = f"{d} ({turma})\n{p}"

        header = f"{'Horário':^15}"
        for dia in dias:
            header += f" | {dia:^35}"
        resultado_str += header + "\n"
        resultado_str += "-"*len(header) + "\n"
        for h in horarios:
            linha = f"{h:^15}"
            for dia in dias:
                aula = horario_final.get((dia, h), "--- VAGO ---")
                linha += f" | {aula.replace(chr(10), ' - '):^35}"
            resultado_str += linha + "\n"
        return resultado_str
    else:
        return "Não foi possível encontrar uma solução que satisfaça as restrições."
