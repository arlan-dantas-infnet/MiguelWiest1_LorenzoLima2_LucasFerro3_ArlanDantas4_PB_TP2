# Scan passivo com OWASP ZAP

## Como foi feito

- Ferramenta: `zaproxy/zap-stable` no Docker, script `zap-baseline.py` (spider + análise passiva, sem ataque ativo).
- Alvo: a API rodando localmente em `http://127.0.0.1:8010` (o container acessa por `http://host.docker.internal:8010`).
- Comando:

```bash
docker run --rm -v "$(pwd)/zap:/zap/wrk/:rw" zaproxy/zap-stable zap-baseline.py \
  -t http://host.docker.internal:8010 -r zap_report_run1.html -I
```

- O spider só alcança as rotas públicas (`/`, `/docs`, `/openapi.json`). As rotas com JWT não foram
  exercitadas pelo scan; elas são cobertas pelos testes em `tests/test_api.py`.

## Resultado

| Rodada | High | Medium | Low | Informational | Relatório |
|---|---|---|---|---|---|
| 1 (antes do ajuste) | 0 | 0 | 1 | 1 | `zap_report_run1.html`, `run1.log` |
| 2 (depois do ajuste) | 0 | 0 | 0 | 1 | `zap_report_run2.html`, `run2.log` |

**O scan não encontrou nenhum finding de severidade Medium ou High**, então não há itens 7.1 a 7.9
para documentar. Os headers HSTS, X-Frame-Options, X-Content-Type-Options e CSP já estavam ativos
antes da primeira rodada, por isso não apareceram como finding.

## Findings Low/Informational (corrigidos mesmo assim)

| Finding | Severidade | O que foi feito |
|---|---|---|
| Cross-Origin-Resource-Policy Header Missing or Invalid (90004) | Low | Adicionado `Cross-Origin-Resource-Policy: same-origin` no middleware de `fastapi/main.py`. Sumiu na rodada 2. |
| Storable and Cacheable Content (10049) | Informational | Adicionado `Cache-Control: no-store` no mesmo middleware. Na rodada 2 a regra passou a aparecer como "Non-Storable Content" (Informational). |

O "Non-Storable Content" que sobrou só avisa que as respostas não são cacheáveis, que é o
comportamento desejado para uma API com dados por usuário. Risco aceito: nenhum.
