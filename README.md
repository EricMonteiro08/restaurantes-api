# API Rede de Restaurantes

Back-end em Python (FastAPI) para uma rede de restaurantes.

## Requisitos
- Python 3.10+
- Git

## Como rodar
```bash
python -m venv venv
source venv/Scripts/activate   # Windows (Git Bash)
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Documentação (Swagger)
Com a API rodando: http://127.0.0.1:8000/docs