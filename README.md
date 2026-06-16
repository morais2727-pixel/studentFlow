# StudentFlow

Aplicação web para estudantes organizarem sessões de foco com técnicas Pomodoro e Ultradiana.

## Estrutura

```
StudentFlow/
├── app.py
├── pages/
│   └── foco.py
├── timers/
│   ├── pomodoro.py
│   ├── ultradian.py
│   └── timer_manager.py
├── requirements.txt
└── README.md
```

## Requisitos

- Python 3.10 ou superior

## Instalação

```bash
cd StudentFlow
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

## Executar

```bash
streamlit run app.py
```

Abra o endereço exibido no terminal (geralmente `http://localhost:8501`).

## Páginas

- **Início** (`app.py`): visão geral do app.
- **Foco** (`pages/foco.py`): timer com Pomodoro ou Ultradiano.

## Técnicas disponíveis

| Técnica    | Foco | Pausa | Pausa longa |
|------------|------|-------|-------------|
| Pomodoro   | 25 min | 5 min | 15 min (a cada 4 ciclos) |
| Ultradiano | 90 min | 20 min | — |

## Controles do timer

- **Iniciar**: começa ou retoma a fase atual.
- **Pausar**: interrompe temporariamente.
- **Pular fase**: avança manualmente para a próxima fase.
- **Reiniciar**: volta ao início do ciclo.
- **Próxima fase**: aparece quando uma fase termina.
