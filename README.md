# Previsão reprodutiva na suinocultura


Estima a chance de fecundação para priorizar o trabalho de campo.

```mermaid
flowchart LR
  D[Dados sintéticos] --> M[Gradient Boosting] --> API[FastAPI]
  API --> P[Painel de prioridade]
  API --> E[Explicação por LLM]
  API --> R[Relatório e drift]
  M --> F[MLflow]
```

## Funcionalidades

- Predição e ranking em lote, com página web
- Relatório de AUC, Brier, calibração e importância das variáveis
- Detecção de drift por PSI
- Explicação em linguagem natural por LLM
- Registro opcional no MLflow

## Como rodar

Variáveis em [.env.example](.env.example). A IA usa qualquer API compatível com OpenAI (Ollama: `LLM_BASE_URL=http://localhost:11434/v1`).

```bash
pip install -r requirements.txt
pytest
uvicorn api:app   # http://localhost:8000 e /docs
python report.py
```

## Tela (Vue 3)

```bash
uvicorn api:app
cd web && npm install && npm run dev   # http://localhost:5173
```

## Plataformas conectadas

- **Databricks**: [notebook medallion](notebooks/medallion.py) (bronze, silver, golden table) e leitura da golden table em `GET /golden`
- **Azure AI Foundry ou APIM para o LLM**: basta ajustar `LLM_BASE_URL` e `APIM_SUBSCRIPTION_KEY`

Os conectores de Azure, Microsoft Graph e Databricks estão prontos para receber credenciais e **não foram testados contra os serviços reais**.

## Limites

As métricas vêm de dados sintéticos e não dizem nada sobre granjas reais. Sem autenticação. Retreinamento automático não implementado.
