from sqlalchemy import create_engine
import pandas as pd
import matplotlib.pyplot as plt

# 🔌 Conexão com o banco via SQLAlchemy
engine = create_engine("mysql+pymysql://root:Pipi080122@localhost/sistema_rh")

# 📊 Função: Distribuição de salários
def plot_distribuicao_salarios():
    consulta = "SELECT salario FROM funcionarios"
    df = pd.read_sql(consulta, engine)
    plt.hist(df["salario"], bins=5, color="skyblue", edgecolor="black")
    plt.title("Distribuição de Salários")
    plt.xlabel("Faixa Salarial (R$)")
    plt.ylabel("Número de Funcionários")
    plt.grid(True)
    plt.tight_layout()
    plt.show()

# 📊 Função: Salário médio por departamento
def plot_media_salarial_departamento():
    consulta = """
    SELECT f.id, f.nome, f.cargo, f.salario, f.data_admissao, d.nome AS departamento
    FROM funcionarios f
    JOIN departamentos d ON f.departamento_id = d.id
    """
    df = pd.read_sql(consulta, engine)
    media_por_departamento = df.groupby("departamento")["salario"].mean().sort_values()
    media_por_departamento.plot(kind="bar", color="slateblue")
    plt.title("Salário Médio por Departamento")
    plt.xlabel("Departamento")
    plt.ylabel("Salário Médio (R$)")
    plt.tight_layout()
    plt.savefig("salario_por_departamento.png")
    plt.show()

# 📊 Função: Histórico de cargos
def plot_historico_cargos():
    consulta = """
    SELECT f.nome, h.cargo_anterior, h.data_mudanca
    FROM historico_cargos h
    JOIN funcionarios f ON h.funcionario_id = f.id
    """
    df_historico = pd.read_sql(consulta, engine)
    plt.figure(figsize=(10, 6))
    for nome in df_historico["nome"].unique():
        historico = df_historico[df_historico["nome"] == nome]
        plt.plot(historico["data_mudanca"], historico["cargo_anterior"], marker="o", label=nome)
    plt.title("Histórico de Cargos")
    plt.xlabel("Data de Mudança")
    plt.ylabel("Cargo Anterior")
    plt.xticks(rotation=45)
    plt.legend()
    plt.tight_layout()
    plt.show()

# 📊 Função: Contagem de funcionários por departamento
def plot_funcionarios_por_departamento():
    consulta = """
    SELECT d.nome AS departamento
    FROM funcionarios f
    JOIN departamentos d ON f.departamento_id = d.id
    """
    df = pd.read_sql(consulta, engine)

# 🧹 Limpeza e validação
    df.dropna(inplace=True)
    df["departamento"] = df["departamento"].astype(str)
    
# 📊 Gráfico
    contagem = df["departamento"].value_counts()
    contagem.plot(kind="bar", color="mediumseagreen")
    plt.title("Número de Funcionários por Departamento")
    plt.xlabel("Departamento")
    plt.ylabel("Quantidade")
    plt.tight_layout()
    plt.show()

plot_distribuicao_salarios()
plot_media_salarial_departamento()
plot_historico_cargos()
plot_funcionarios_por_departamento()

