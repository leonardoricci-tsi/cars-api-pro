# 🚗 Cars API Pro

API de gerenciamento de carros feita com **FastAPI**, suportando tanto **banco relacional (SQLite/SQLModel)** quanto **não-relacional (MongoDB)**.  
Projeto desenvolvido para estudo de criação de APIs modernas e boas práticas.

---

## ✨ Funcionalidades

- CRUD de carros (criar, listar, buscar por ID, atualizar e excluir).
- Suporte a **SQLite** (relacional) e **MongoDB** (NoSQL).
- Autenticação simples via **Bearer Token** (`admin-token`).
- Upload de imagens via URL para cada carro.
- Documentação automática com **Swagger UI** (`/docs`).
- Métricas prontas para Prometheus (`/metrics`).

---

## 🛠️ Tecnologias

- [Python 3.13](https://www.python.org/)
- [FastAPI](https://fastapi.tiangolo.com/)
- [Uvicorn](https://www.uvicorn.org/)
- [SQLModel](https://sqlmodel.tiangolo.com/)
- [MongoDB + Motor](https://www.mongodb.com/)
- [Docker](https://www.docker.com/) (para rodar o MongoDB)
- [Prometheus FastAPI Instrumentator](https://github.com/trallnag/prometheus-fastapi-instrumentator)

---

## 📦 Instalação e uso

### 1. Clone o repositório
```bash
git clone https://github.com/seu-usuario/cars-api-pro.git
cd cars-api-pro

### 2.Crie um ambiente virtual
python3 -m venv .venv
source .venv/bin/activate

### 3. Instale Inndependecias
python -m pip install -r requirements.txt

###4.Suba o mongo
docker run -d --name mongo -p 27017:27017 mongo

### 5. Rode a API
.venv/bin/uvicorn app.main:app --reload


📖 Documentação da API

http://127.0.0.1:8000/docs
Authorization: Bearer admin-token
