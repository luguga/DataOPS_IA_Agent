import os
import subprocess
from google import genai

def obter_diff_pr() -> str:
    # Compara o branch atual com a master
    resultado = subprocess.run(
        ["git", "diff", "origin/master...HEAD", "--", "*.py"],
        capture_output=True,
        text=True,
        check=True
    )
    return resultado.stdout

def revisar_codigo(diff: str) -> str:
    if not diff.strip():
        return "Nenhuma alteração em arquivos Python encontrada neste PR."

    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

    prompt = f"""
    Você é um Engenheiro de Dados Sênior revisando um Pull Request (Code Review).
    Analise o git diff abaixo com foco rigoroso em:
    1. Performance PySpark / Databricks (ex: uso indevido de .collect(), UDFs lentas, falta de particionamento).
    2. FinOps (operações que geram custo excessivo de computação ou scan desnecessário).
    3. Governança e Boas Práticas (hardcoded secrets, falta de tratamento de erro).

    Seja direto, construtivo e use bullet points curtos. Se estiver tudo ótimo, apenas aprove com um resumo rápido.

    GIT DIFF:
    ```diff
    {diff}
    ```
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config={"temperature": 0.2},
    )
    return response.text

if __name__ == "__main__":
    diff_atual = obter_diff_pr()
    parecer = revisar_codigo(diff_atual)
    print(parecer)
