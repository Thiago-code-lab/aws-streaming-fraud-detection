<picture>
  <source media="(max-width: 600px)" srcset="docs/images/abertura-celular.svg">
  <img src="docs/images/abertura.svg" width="100%" alt="Mil transações sintéticas empilhadas pela pontuação de risco. 223 têm 35 pontos ou mais e são marcadas como suspeitas.">
</picture>

# Pipeline de Detecção de Fraudes na AWS

Projeto educacional de Engenharia de Dados. Ele gera transações sintéticas, soma pontos de risco com regras explicáveis e deixa o resultado pronto para consulta com SQL no Amazon Athena. Roda inteiro no seu computador, sem conta na AWS.

Não usa Machine Learning e não é um sistema antifraude de produção.

[English](README.en.md) | [Rodar agora](#demo-local) | [Na AWS](#aws) | [Documentação](#documentacao) | [Página do projeto](https://thiago-code-lab.github.io/aws-streaming-fraud-detection/)

<a id="demo-local"></a>

## Rodar no seu computador

Você precisa do Python 3.11 ou superior.

```bash
git clone https://github.com/Thiago-code-lab/aws-streaming-fraud-detection.git
cd aws-streaming-fraud-detection
python -m pip install -r requirements.txt
python -m fraud_detection demo --transactions 1000 --seed 42
```

São as mesmas 1.000 transações da imagem acima: com a seed 42, 223 saem como suspeitas. O resumo aparece no terminal e os arquivos ficam em `data/local/`, com os eventos em JSON e as avaliações em JSON e Parquet particionado.

Para apagar tudo que a demonstração criou, use `python scripts/clean_local.py`.

<a id="decisao"></a>

## Como uma transação vira suspeita

<picture>
  <source media="(max-width: 600px)" srcset="docs/images/decisao-celular.svg">
  <img src="docs/images/decisao.svg" width="100%" alt="Seis regras acionadas somam 125 pontos. O limite é 100, e a transação é classificada como risco alto.">
</picture>

Cada regra olha um sinal e soma pontos. O total para em 100, e cada ponto fica registrado com a regra e a evidência que o causou.

| Regra | Quando soma | Pontos |
| --- | --- | ---: |
| `high_amount` | Valor acima de 4.500 | 35 |
| `burst_transactions` | 3 ou mais transações do cliente em 120 segundos | 30 |
| `profile_amount_mismatch` | Valor acima de 4 vezes o perfil do cliente | 25 |
| `risky_location` | UF na lista de risco (AC, RR e RO, valores de exemplo) | 20 |
| `combined_risk_signals` | Valor alto, UF de risco e fora da UF usual | 20 |
| `device_change` | Aparelho diferente do usual | 15 |
| `unusual_hour` | Entre 0h e 5h59 | 10 |

De 0 a 34 pontos o risco é baixo, de 35 a 69 é médio e a partir de 70 é alto. Médio e alto contam como suspeita. Todos os limites mudam por variável de ambiente, e o cálculo completo está em [Regras de fraude](docs/fraud-rules.md).

<a id="arquitetura"></a>

## Arquitetura

<picture>
  <source media="(max-width: 600px)" srcset="docs/images/arquitetura-celular.svg">
  <img src="docs/images/arquitetura.svg" width="100%" alt="Gerador, S3 Raw, motor de regras, S3 Processed em Parquet, Glue e Athena. Kinesis e Lambda são um caminho opcional.">
</picture>

| Modo | Para quê | Precisa de AWS? |
| --- | --- | --- |
| Local | Estudar e testar sem credenciais | Não |
| Lote | Data Lake com S3, Parquet, Glue Data Catalog e Athena | Sim |
| Streaming | Ingestão contínua com Kinesis e Lambda, desligada por padrão | Sim |

<a id="aws"></a>

## Levar para a AWS

Você precisa do AWS CLI configurado, do Terraform 1.6 ou superior e de permissão para criar os recursos do plano.

```bash
cd terraform/environments/dev
cp terraform.tfvars.example terraform.tfvars
# edite unique_suffix antes de planejar
terraform init -backend=false
terraform plan
```

> [!WARNING]
> S3, Athena, Glue, CloudWatch e Kinesis podem gerar cobrança. Leia a [estimativa de custos](docs/cost-estimation.md) e revise o plano antes de um `terraform apply`.

Com os dados no Athena, as consultas de `analytics/queries/` respondem quantas transações entraram por hora, quais regras mais acionaram e quais UFs concentram suspeitas.

<details>
<summary>Estrutura do repositório</summary>

```text
.
├── src/fraud_detection/   # Pipeline, CLI, regras e persistência
├── tests/                 # Testes automatizados
├── terraform/             # Infraestrutura AWS
├── analytics/             # Consultas do Amazon Athena
└── docs/                  # Documentação complementar
```

</details>

<details>
<summary>Limitações e segurança</summary>

- Um `risk_level` alto indica suspeita educacional. Não confirma fraude.
- Regras fixas podem gerar falsos positivos e falsos negativos.
- Os dados são sintéticos, sem nomes completos nem números de cartão. `masked_card` é um token mascarado.
- Não use em produção sem revisão técnica, jurídica, de segurança e de compliance.
- Não deixe `force_destroy` ligado em ambientes que precisam durar.

</details>

<a id="documentacao"></a>

## Documentação

| Para | Leia |
| --- | --- |
| Entender | [Arquitetura](docs/architecture.md), [Regras de fraude](docs/fraud-rules.md), [Contrato de dados](docs/data-contract.md) |
| Executar | [Demonstração local](docs/local-demo.md), [Lote](docs/batch-mode.md), [Streaming](docs/streaming-mode.md), [Deploy na AWS](docs/aws-deployment.md) |
| Analisar | [Consultas com Athena](docs/athena-analytics.md) |
| Cuidar | [Segurança](docs/security.md), [Custos](docs/cost-estimation.md) |
| Estudar | [Trilha de aprendizado](docs/learning-path.md) |

<a id="contribuicao"></a>

## Contribuir e continuar aprendendo

Contribuições são bem-vindas em Python, Terraform, testes e documentação. Comece pelo [CONTRIBUTING.md](CONTRIBUTING.md).

O repositório é gratuito e completo sem o curso. Quem quiser aulas pode ver [Engenharia de Dados na AWS: do Zero aos Projetos Reais](https://www.udemy.com/course/engenharia-de-dados-na-aws-do-zero-aos-projetos-reais/?referralCode=E28670B9116BA68E08A9) ou entrar no [grupo da CloudStudy no WhatsApp](https://chat.whatsapp.com/Lsuexbkt1oELAGX8nCH2La?mode=gi_t).

Feito por [Thiago Cardoso](https://github.com/Thiago-code-lab), sob a [licença MIT](LICENSE).
