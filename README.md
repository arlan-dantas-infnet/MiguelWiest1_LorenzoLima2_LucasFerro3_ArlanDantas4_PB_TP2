# Projeto de Bloco - TP2

EDA completa do Customer Support Ticket Dataset e API FastAPI com os controles do OWASP Top 10
aplicados e auditada com OWASP ZAP. Projeto de Bloco (Análise e Segurança de Agentes de IA), Infnet.

Equipe: Miguel Wiest / Lorenzo Lima / Lucas Ferro / Arlan Dantas

## O que tem aqui

- `eda/eda.ipynb`: EDA em 8 etapas (1.1 a 1.8) com correlações, 3 testes de hipótese (Mann-Whitney e
  t de Welch), outliers e conclusões.
- `fastapi/`: API com JWT, SQLite acessado via SQLModel, validação `extra="forbid"`, controle de
  ownership (BOLA), headers de segurança, CORS com lista de origens e rate limit no login.
- `zap/`: relatórios do scan passivo e a análise em `scan_passivo_zap.md`.
- `tests/`: testes com pytest.

## Instalação

```bash
python -m venv venv
venv\Scripts\activate        # Linux/Mac: source venv/bin/activate
pip install -r requirements.txt
```

## Banco de dados

O `fastapi/database.db` já vai pronto no repositório. Para recriar do zero (apaga o arquivo e popula de novo):

```bash
cd fastapi
python sqlite_database.py
```

O script usa `sqlite3` e cria as tabelas `users` e `predictions` (cada predição tem `owner_id`).
Usuários de exemplo:

| usuário | senha | predições |
|---|---|---|
| admin | AdminInfnet2026! | ids 1 e 2 |
| fernanda | Fernanda2026! | ids 3 e 4 |

A API só consulta o banco por SQLModel (`fastapi/models/tables.py`), sem SQL escrito à mão.

## Rodando a API

```bash
cd fastapi
uvicorn main:app --port 8010
```

Swagger em http://127.0.0.1:8010/docs. Para usar um segredo fixo no JWT, defina `JWT_SECRET_KEY`
antes de subir; sem isso um segredo aleatório é gerado a cada execução.

| Rota | Auth | Descrição |
|---|---|---|
| GET `/health` | não | status |
| POST `/auth/token` | não | login (form `username`/`password`), limite de 10 por minuto por IP |
| GET `/auth/me` | JWT | usuário logado |
| POST `/predict` | JWT | classifica o texto e salva a predição para o usuário logado |
| GET `/predictions` | JWT | lista só as predições do usuário |
| GET `/predictions/{id}` | JWT | devolve a predição se for do usuário, senão 404 |

Exemplo:

```bash
TOKEN=$(curl -s -X POST localhost:8010/auth/token -d "username=admin&password=AdminInfnet2026!" | python -c "import sys,json;print(json.load(sys.stdin)['access_token'])")
curl -H "Authorization: Bearer $TOKEN" localhost:8010/predictions/1
```

## Controles de segurança

- BOLA: `GET /predictions/{id}` compara `owner_id` com o usuário do token. Se for de outro usuário
  devolve 404, igual a um id que não existe, para não revelar quais ids existem.
- Entrada: os modelos de request usam `extra="forbid"`, então campos a mais dão 422.
- Headers (middleware em `main.py`): HSTS, X-Frame-Options, X-Content-Type-Options e
  Content-Security-Policy (mais Cross-Origin-Resource-Policy e Cache-Control: no-store, por causa do ZAP). `/docs` e `/redoc` têm uma CSP mais aberta porque carregam JS do jsdelivr.
- CORS: só `http://localhost:3000` e `http://127.0.0.1:3000`, métodos GET e POST.
- Rate limit: SlowAPI em `/auth/token`, 10 requisições por minuto por IP (a 11ª recebe 429).
- Senhas com bcrypt; login com erro responde sempre a mesma mensagem.

## Testes

```bash
pytest tests -v
```

Os três pedidos no enunciado são `test_acesso_sem_token`, `test_recurso_de_outro_usuario` e
`test_campo_extra_no_body`. Há também testes do rate limit, dos headers e do CORS.

## ZAP

Scan passivo (`zap-baseline.py`) contra a API local. Relatórios e a análise dos findings Medium/High
estão em `zap/`. Como repetir:

```bash
cd fastapi && uvicorn main:app --host 0.0.0.0 --port 8010
docker run --rm -v "$(pwd)/zap:/zap/wrk/:rw" zaproxy/zap-stable zap-baseline.py -t http://host.docker.internal:8010 -r zap_report_baseline.html -I
```

## Estrutura

```text
TP2/
├── README.md
├── requirements.txt
├── data/customer_support_tickets.csv
├── eda/eda.ipynb
├── fastapi/
│   ├── main.py              # app, CORS, headers, limiter
│   ├── db.py                # engine e sessão SQLModel
│   ├── rate_limit.py
│   ├── sqlite_database.py   # cria e popula o database.db (sqlite3)
│   ├── database.db
│   ├── models/              # tables.py (SQLModel) e schemas.py (Pydantic)
│   ├── routes/              # health, auth, predict
│   └── security/auth.py     # JWT e bcrypt
├── tests/test_api.py
├── zap/                     # relatórios e scan_passivo_zap.md
└── others/                  # DFD e matriz CIA do TP1
```
