from pyspark.sql import SparkSession
from pyspark.sql.functions import udf, col
from pyspark.sql.types import StringType

#criação da APP pipeline vendas
spark = SparkSession.builder.appName("PipelineVendasTeste").getOrCreate()

# ARMADILHA 1 (FinOps / I/O): Leitura sem filtro de partição (full scan no S3)
df_raw = spark.sql("SELECT * FROM bronze.transacoes_globais")

# ARMADILHA 2 (Performance): UDF em Python puro em vez de funções nativas do Spark
def classificar_ticket(valor):
    if valor is None:
        return "DESCONHECIDO"
    return "ALTO" if valor > 1000 else "PADRAO"

classificar_udf = udf(classificar_ticket, StringType())
df_transformado = df_raw.withColumn("categoria_ticket", classificar_udf(col("valor_total")))

# ARMADILHA 3 (OOM no Driver): Trazendo todos os dados para a memória do driver com .collect()
todos_registros = df_transformado.collect()
print(f"Total de registros processados: {len(todos_registros)}")

# ARMADILHA 4 (Governança): Credencial hardcoded no código
api_token_externo = "sk-prod-987654321-token-secreto"

df_transformado.write.format("delta").mode("overwrite").saveAsTable("silver.vendas_classificadas")
