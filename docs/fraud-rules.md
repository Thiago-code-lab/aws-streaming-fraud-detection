# Regras de fraude

As regras atuais são:

- `high_amount`: valor acima do limite configurado.
- `profile_amount_mismatch`: valor incompatível com perfil sintético.
- `risky_location`: estado presente na lista educacional de risco.
- `burst_transactions`: múltiplas transações do mesmo cliente sintético em janela curta.
- `device_change`: dispositivo diferente do usual.
- `unusual_hour`: horário incomum.
- `combined_risk_signals`: combinação de valor, localização e mudança de estado.

Cada regra tem identificador, descrição, peso e evidências. A pontuação é limitada a 100 e classificada como `low`, `medium` ou `high`.

Limitação: regras estáticas podem gerar falsos positivos e falsos negativos. Um modelo de ML futuro poderia consumir o mesmo contrato de dados e devolver uma pontuação probabilística, mantendo as regras como camada explicável.

## Regras avaliadas

As regras reais implementadas em `src/fraud_detection/domain/rules.py` são:

| Regra | O que observa | Quando é acionada | Peso | Evidência produzida |
| --- | --- | --- | ---: | --- |
| `high_amount` | Valor da transação | `amount` maior que `FRAUD_HIGH_AMOUNT_THRESHOLD`, padrão `4500`. | 35 | `threshold` usado na avaliação. |
| `profile_amount_mismatch` | Compatibilidade com perfil sintético | `amount` maior que `customer_profile_amount * FRAUD_PROFILE_AMOUNT_MULTIPLIER`, padrão `4`. | 25 | `profile_limit` calculado. |
| `risky_location` | UF da transação | `state` presente em `FRAUD_RISKY_STATES`, padrão `AC,RR,RO`. | 20 | UF da transação. |
| `burst_transactions` | Frequência recente do cliente sintético | Pelo menos `FRAUD_BURST_MIN_TRANSACTIONS`, padrão `3`, dentro de `FRAUD_BURST_WINDOW_SECONDS`, padrão `120`. | 30 | Janela em segundos e quantidade na janela. |
| `device_change` | Dispositivo usado | `device_type` diferente de `customer_usual_device_type`. | 15 | Dispositivo observado e dispositivo usual. |
| `unusual_hour` | Hora do evento | Hora presente em `FRAUD_UNUSUAL_HOURS`, padrão `0,1,2,3,4,5`. | 10 | Hora acionada. |
| `combined_risk_signals` | Combinação de valor, UF e perfil | Valor acima de 75% do limite de alto valor, UF de risco e UF diferente da UF usual do cliente. | 20 | UF da transação e UF usual. |

Todas as regras são configuráveis por variáveis de ambiente e não dependem diretamente de `boto3`.

## Cálculo da pontuação

O módulo `src/fraud_detection/domain/scoring.py` combina as evidências assim:

```text
risk_score = min(100, soma dos pesos das regras acionadas)
```

Classificação padrão:

| Faixa de pontuação | `risk_level` | Interpretação |
| ---: | --- | --- |
| 0 a 34 | `low` | Transação sem sinais suficientes para alerta. |
| 35 a 69 | `medium` | Transação suspeita; merece análise. |
| 70 a 100 | `high` | Transação com múltiplos ou fortes sinais de risco. |

No código, uma avaliação é considerada suspeita quando `risk_level` é `medium` ou `high`.

Na prática:

- duas transações com valor semelhante podem receber scores diferentes se acionarem regras diferentes;
- uma única regra de peso alto pode elevar o risco;
- vários sinais moderados podem se acumular;
- o resultado guarda as regras acionadas em `triggered_rules`;
- a decisão pode ser auditada por meio de `rule_evidence` e `rules_version`.

## Exemplo completo de decisão

Exemplo ilustrativo baseado nas regras atuais:

```json
{
  "transaction_id": "tx_exemplo_001",
  "amount": 7000.0,
  "state": "AC",
  "device_type": "desktop",
  "customer_profile_amount": 100.0,
  "customer_home_state": "SP",
  "customer_usual_device_type": "mobile",
  "masked_card": "card_****_abc123",
  "event_timestamp": "2026-01-01T02:00:00+00:00"
}
```

Avaliação esperada:

| Verificação | Resultado | Peso adicionado |
| --- | --- | ---: |
| Valor acima de `4500` | Acionada | 35 |
| Valor acima de `100 * 4` | Acionada | 25 |
| UF `AC` na lista de risco | Acionada | 20 |
| Dispositivo diferente do usual | Acionada | 15 |
| Horário `02h` em janela incomum | Acionada | 10 |
| Combinação de valor, UF de risco e mudança de UF | Acionada | 20 |
| Múltiplas transações em janela curta | Não acionada neste exemplo | 0 |

Soma dos pesos: `125`. Como o score é limitado a 100, o resultado final é:

```json
{
  "transaction_id": "tx_exemplo_001",
  "risk_score": 100,
  "risk_level": "high",
  "triggered_rules": [
    "high_amount",
    "profile_amount_mismatch",
    "risky_location",
    "device_change",
    "unusual_hour",
    "combined_risk_signals"
  ],
  "rules_version": "2026-07"
}
```

A decisão é explicável porque cada ponto do score aponta para uma regra e uma evidência.

Em uma solução antifraude real, a decisão poderia combinar regras de negócio, modelos estatísticos, Machine Learning, histórico comportamental, validações de risco e revisão humana. Neste repositório, a decisão cabe ao motor de regras implementado no pipeline, de acordo com critérios definidos pelo desenvolvedor.
