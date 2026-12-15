import os
from google import genai
from pydantic import BaseModel, Field

# 1. Define o contrato de saída estruturada (boas práticas de engenharia)
class DiagnosticoPipeline(BaseModel):
    causa_raiz: str = Field(description="Resumo técnico direto do motivo da falha")
    categoria: str = Field(description="Ex: Schema Drift, OOM, Permissão IAM, Sintaxe SQL")
    severidade: str = Field(description="Alta, Média ou Baixa")
    correcao_sugerida: str = Field(description="Trecho de código PySpark/SQL corrigido")
    acao_imediata: str = Field(description="O que o engenheiro de plantão deve fazer agora")

def analisar_falha_pipeline(nome_job: str, codigo_pyspark: str, log_erro: str) -> DiagnosticoPipeline:
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    
    prompt = f"""
    Você é um Engenheiro de Dados Sênior especialista em Databricks, PySpark e Delta Lake.
    Analise a falha do job abaixo e forneça um diagnóstico preciso.

    JOB: {nome_job}

    CÓDIGO EXECUTADO:
    ```python
    {codigo_pyspark}
    ```

    LOG DE ERRO:
    {log_erro}
    """

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config={
            "response_mime_type": "application/json",
            "response_schema": DiagnosticoPipeline,
            "temperature": 0.1, # Baixa temperatura para evitar alucinações
        },
    )
    
    return DiagnosticoPipeline.model_validate_json(response.text)

# 2. Simulação de uma falha real de Delta Lake (Schema Mismatch)
if __name__ == "__main__":
    codigo_exemplo = """
    df_novos = spark.read.parquet("s3://bucket-bronze/vendas/2026-12-15/")
    df_novos.write.format("delta").mode("append").saveAsTable("silver.vendas_consolidadas")
    """
    
    log_exemplo = """
    AnalysisException: A schema mismatch detected when writing to the Delta table (Table ID: 8f92a1).
    To enable schema migration using DataFrameWriter or DataStreamWriter, please set:
    '.option("mergeSchema", "true")'.
    Table schema: root |-- id_venda: long |-- valor: double
    Data schema: root |-- id_venda: long |-- valor: double |-- cupom_desconto: string
    """

    resultado = analisar_falha_pipeline(
        nome_job="ingestao_silver_vendas",
        codigo_pyspark=codigo_exemplo,
        log_erro=log_exemplo
    )

    print("=== DIAGNÓSTICO DO AGENTE DE DATAOPS ===")
    print(resultado.model_dump_json(indent=2))