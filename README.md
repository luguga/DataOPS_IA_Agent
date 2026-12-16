# 🤖 DataOps AI Agent — Triagem e Diagnóstico Automático de Pipelines

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)
![Databricks](https://img.shields.io/badge/Databricks-PySpark_&_Delta-FF3621?logo=databricks&logoColor=white)
![LLM](https://img.shields.io/badge/GenAI-Gemini_&_Pydantic-8E75B2)

Prova de Conceito (PoC) de um **Agente de IA aplicado à Engenharia de Dados (AIOps / DataOps)** projetado para automatizar a análise de falhas em pipelines de dados (Databricks Workflows, AWS Glue ou Step Functions).

Em vez de apenas disparar alertas genéricos de erro, o agente intercepta o *stack trace* e o trecho de código executado, realiza o diagnóstico técnico e retorna um **contrato JSON estruturado** com a causa raiz, severidade, ação imediata e sugestão de correção.

---

## 🎯 Problema & Solução

* **O Problema:** Em ambientes analíticos de grande escala (arquiteturas Medallion com dezenas/centenas de jobs diários), engenheiros gastam tempo significativo fazendo triagem manual de erros recorrentes como *Schema Drift*, *Out of Memory (OOM)*, gargalos de *Shuffle* ou falhas de permissão IAM.
* **A Solução:** Uma camada inteligente de observabilidade que atua antes da intervenção humana, reduzindo o **MTTR** (*Mean Time to Recovery*) e padronizando o diagnóstico inicial para o time de plantão.

---

## 🏗️ Arquitetura da Solução

```text
[Databricks Workflow / AWS Glue]
               │
        (Falha no Job)
               ▼
[Webhook / Lambda / EventBridge] ──► Coleta Stack Trace + Código do Job
               │
               ▼
[Agente Python (agente_diagnostico.py)]
   ├── Validação de Contrato (Pydantic)
   ├── Prompt Engineering (Temperatura 0.1)
   └── LLM API (Gemini / OpenAI / Bedrock)
               │
               ▼
[Saída JSON Estruturada] ──► Alerta enriquecido no Slack / Ticket no Jira
```

---

## 🛡️ Boas Práticas de Engenharia, Governança e FinOps

Este projeto foi desenhado seguindo padrões de produção para uso corporativo de LLMs:

1. **Saídas Estruturadas (*Structured Outputs*):** Uso de `Pydantic` para garantir que a resposta da LLM siga rigorosamente um schema JSON validado, permitindo integração direta com APIs do Slack, Jira ou PagerDuty sem falhas de *parsing*.
2. **Controle de Alucinação:** Configuração determinística (`temperature=0.1`) e instrução de sistema restrita ao contexto técnico de PySpark e Delta Lake.
3. **Privacidade e Segurança (Zero PII):** O agente analisa exclusivamente **metadados de schema**, **código-fonte** e **logs de erro**, garantindo que nenhum dado sensível ou registro das tabelas seja enviado para APIs externas.
4. **Eficiência de Custos (FinOps):** Prompts enxutos e uso de modelos rápidos/econômicos (`gemini-3.5-flash-lite`), mantendo o custo de triagem próximo a zero mesmo em ambientes com alto volume de execuções.

---

## 🚀 Como Executar Localmente

### 1. Clone o repositório e instale as dependências
```bash
git clone https://github.com
cd dataops-ai-agent
pip install google-genai pydantic
```

### 2. Configure sua chave de API
```bash
export GEMINI_API_KEY="sua-chave-aqui"
```

### 3. Execute a simulação de falha (*Schema Mismatch* no Delta Lake)
```bash
python agente_diagnostico.py
```

### Exemplo de Saída Gerada:
```json
{
  "causa_raiz": "A tabela Delta 'silver.vendas_consolidadas' rejeitou a escrita devido à adição da nova coluna 'cupom_desconto' no DataFrame de origem (Schema Drift).",
  "categoria": "Schema Drift",
  "severidade": "Média",
  "correcao_sugerida": "df_novos.write.format('delta').mode('append').option('mergeSchema', 'true').saveAsTable('silver.vendas_consolidadas')",
  "acao_imediata": "Validar com o time produtor se a coluna 'cupom_desconto' é esperada no contrato de dados antes de habilitar o mergeSchema ou atualizar o DDL da tabela Silver."
}
```

---

## 🗺️ Próximos Passos (Roadmap)

- [ ] Integração via **GitHub Actions** para revisão automática de Pull Requests (verificação de boas práticas PySpark e custos de cluster).
- [ ] Envio automático do diagnóstico formatado via **Webhook do Slack**.
- [ ] Suporte a *Function Calling* para consultar o histórico de commits recentes do arquivo que falhou.
