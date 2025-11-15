# Gerador de Horários Escolares

Sistema inteligente para geração automática de horários escolares com otimização usando programação por restrições.

## Descrição

Este projeto utiliza o Google OR-Tools (CP-SAT Solver) para gerar horários escolares otimizados, considerando diversas restrições e preferências. A interface gráfica é desenvolvida com CustomTkinter.

## Funcionalidades

- **Restrições Rígidas:**
  - Alocação exata de aulas por semana
  - Evita conflitos de professores (um professor, um horário)
  - Evita conflitos de turmas (uma turma, um horário)

- **Otimizações:**
  - Minimização de janelas no horário dos professores
  - Preferências de turno para professores
  - Evita aulas da mesma disciplina em dias consecutivos
  - Balanceamento de carga cognitiva (controle de disciplinas difíceis por dia)
  - Preferências de horário por disciplina

## Requisitos

- Python 3.7+
- OR-Tools
- CustomTkinter

## Instalação

```bash
pip install -r requirements.txt
```

## Uso

Execute o aplicativo:

```bash
python app.py
```

A interface apresentará um exemplo de entrada em formato JSON que pode ser modificado conforme suas necessidades.

### Formato de Entrada

```json
{
    "professores": ["Prof. João", "Prof. Maria"],
    "disciplinas": ["Mat A", "Fis A"],
    "dias": ["Segunda", "Terca", "Quarta", "Quinta", "Sexta"],
    "horarios": ["07:30-09:10", "09:30-11:10"],
    "disciplina_turma": {
        "Mat A": "Turma 1",
        "Fis A": "Turma 1"
    },
    "restricoes": {
        "aulas_por_semana": {
            "Mat A": 2,
            "Fis A": 3
        },
        "professores_habilitados": {
            "Prof. João": ["Mat A"],
            "Prof. Maria": ["Fis A"]
        },
        "otimizacoes": {
            "penalidade_janela_professor": 5,
            "penalidade_dias_consecutivos": 20,
            "balanceamento_carga_cognitiva": {
                "disciplinas_dificeis": ["Mat A"],
                "max_dificeis_por_dia": 1,
                "penalidade": 50
            }
        }
    }
}
```

## Estrutura do Projeto

- `app.py` - Interface gráfica com CustomTkinter
- `logica_horario.py` - Lógica de otimização usando OR-Tools CP-SAT
- `requirements.txt` - Dependências do projeto

## Tecnologias

- **Google OR-Tools**: Solver de programação por restrições
- **CustomTkinter**: Interface gráfica moderna
- **Python**: Linguagem de programação

## Licença

MIT
