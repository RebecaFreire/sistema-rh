from flask import Flask, jsonify, render_template, request, redirect, session
from werkzeug.security import check_password_hash, generate_password_hash
from sqlalchemy import create_engine, text
import pandas as pd
import matplotlib.pyplot as plt
import base64
from io import BytesIO

app = Flask(__name__)
app.secret_key = "segredo-super-seguro"
@app.route("/")
def home():
    return redirect("/login")  # ou render_template("home.html") se quiser uma página inicial

# Conexão com o banco de dados
engine = create_engine("mysql+pymysql://root:Pipi080122@localhost/sistema_rh")

# ROTAS DE DADOS
@app.route("/salarios")
def salarios():
    consulta = "SELECT salario FROM funcionarios"
    df = pd.read_sql(consulta, engine)
    hist = df["salario"].value_counts().sort_index().to_dict()
    return jsonify(hist)

@app.route("/media-salarial")
def media_salarial():
    consulta = """
    SELECT d.nome AS departamento, AVG(f.salario) AS media
    FROM funcionarios f
    JOIN departamentos d ON f.departamento_id = d.id
    GROUP BY d.nome
    """
    df = pd.read_sql(consulta, engine)
    return df.to_json(orient="records")

@app.route("/funcionarios-por-departamento")
def funcionarios_por_departamento():
    consulta = """
    SELECT d.nome AS departamento
    FROM funcionarios f
    JOIN departamentos d ON f.departamento_id = d.id
    """
    df = pd.read_sql(consulta, engine)
    contagem = df["departamento"].value_counts().to_dict()
    return jsonify(contagem)

@app.route("/salarios-por-cargo")
def salarios_por_cargo():
    consulta = """
    SELECT cargo, ROUND(AVG(salario), 2) AS media_salarial
    FROM funcionarios
    GROUP BY cargo
    """
    df = pd.read_sql(consulta, engine)
    return jsonify(df.to_dict(orient="records"))

@app.route("/tempo-de-casa")
def tempo_de_casa():
    consulta = """
    SELECT nome, DATEDIFF(CURDATE(), data_admissao) AS dias_na_empresa
    FROM funcionarios
    """
    df = pd.read_sql(consulta, engine)
    return df.to_json(orient="records")

@app.route("/historico-de-cargos")
def historico_de_cargos():
    consulta = """
    SELECT f.nome, h.cargo_anterior, h.data_mudanca
    FROM historico_cargos h
    JOIN funcionarios f ON h.funcionario_id = f.id
    """
    df = pd.read_sql(consulta, engine)
    return df.to_json(orient="records")
# Função para gerar gráfico de salários por cargo
def gerar_grafico_salario_por_cargo():
    consulta = """
    SELECT cargo, AVG(salario) AS media
    FROM funcionarios
    GROUP BY cargo
    """
    df = pd.read_sql(consulta, engine)

    fig, ax = plt.subplots()
    ax.bar(df["cargo"], df["media"], color="skyblue")
    ax.set_title("Média Salarial por Cargo")
    ax.set_ylabel("Salário (R$)")
    ax.set_xlabel("Cargo")
    plt.xticks(rotation=45)

    buf = BytesIO()
    fig.tight_layout()
    fig.savefig(buf, format="png")
    buf.seek(0)
    imagem_base64 = base64.b64encode(buf.read()).decode("utf-8")
    buf.close()
    plt.close(fig)

    return imagem_base64
# DASHBOARD
@app.route("/dashboard")
def dashboard():
    if "usuario" not in session:
        return redirect("/login")

    consulta = """
        SELECT cargo, ROUND(AVG(salario), 2) AS media_salarial
        FROM funcionarios
        GROUP BY cargo
    """
    df = pd.read_sql(consulta, engine)
    return render_template("dashboard.html", dados=df.to_dict(orient="records"))

# LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        usuario = request.form["usuario"]
        senha = request.form["senha"]

        query = text("SELECT * FROM usuarios WHERE email = :email")
        with engine.connect() as conn:
            dados = conn.execute(query, {"email": usuario}).mappings().first()

        if dados and check_password_hash(dados["senha_hash"], senha):
            session["usuario"] = dados["nome"]
            session["tipo"] = dados["tipo"]

            if dados["tipo"] == "admin":
                return redirect("/admin")
            else:
                return redirect("/funcionario")
        else:
            return render_template("login.html", erro="Login inválido")

    return render_template("login.html")

# CADASTRO
@app.route("/cadastro", methods=["GET", "POST"])
def cadastro():
    if request.method == "POST":
        nome = request.form.get("nome")
        email = request.form.get("email")
        senha = request.form.get("senha")
        tipo = request.form.get("tipo")

        if not nome or not email or not senha or not tipo:
            return render_template("cadastro.html", erro="Todos os campos são obrigatórios.")

        senha_hash = generate_password_hash(senha)

        consulta = text("SELECT * FROM usuarios WHERE email = :email")
        with engine.connect() as conn:
            resultado = conn.execute(consulta, {"email": email})
            existente = resultado.fetchone()

        if existente:
            return render_template("cadastro.html", erro="E-mail já cadastrado.")

        try:
            query = text("""
                INSERT INTO usuarios (nome, email, senha_hash, tipo)
                VALUES (:nome, :email, :senha_hash, :tipo)
            """)
            with engine.begin() as conn:
                conn.execute(query, {
                    "nome": nome,
                    "email": email,
                    "senha_hash": senha_hash,
                    "tipo": tipo
                })
            return redirect("/login")
        except Exception as e:
            print("Erro ao cadastrar:", e)
            return render_template("cadastro.html", erro="Erro ao salvar no banco.")

    return render_template("cadastro.html")

# RECUPERAR SENHA
@app.route("/recuperar-senha", methods=["GET", "POST"])
def recuperar_senha():
    if request.method == "POST":
        email = request.form["email"]
        nova_senha = request.form["nova_senha"]
        senha_hash = generate_password_hash(nova_senha)

        query = text("UPDATE usuarios SET senha_hash = :senha_hash WHERE email = :email")
        with engine.connect() as conn:
            resultado = conn.execute(query, {
                "senha_hash": senha_hash,
                "email": email
            })

        if resultado.rowcount == 0:
            return render_template("recuperar_senha.html", erro="E-mail não encontrado.")
        else:
            return redirect("/login")

    return render_template("recuperar_senha.html")

# LOGOUT
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

# PERFIL FUNCIONÁRIO
@app.route("/perfil")
def perfil():
    if "usuario" not in session or session["tipo"] != "funcionario":
        return redirect("/login")

    consulta = text("""
        SELECT nome, cargo, salario, data_admissao
        FROM funcionarios
        WHERE nome = :nome
    """)
    with engine.connect() as conn:
        resultado = conn.execute(consulta, {"nome": session["usuario"]})
        dados = resultado.fetchone()

    return render_template("perfil.html", dados=dados)

# ÁREA ADMINISTRATIVA
@app.route("/admin")
def admin():
    if "usuario" not in session or session["tipo"] != "admin":
        return redirect("/login")
    return render_template("admin.html", nome=session["usuario"])
@app.route("/dados-por-cargo")
def dados_por_cargo():
    cargo = request.args.get("cargo")

    consulta = """
        SELECT cargo, ROUND(AVG(salario), 2) AS media_salarial
        FROM funcionarios
    """

    if cargo:
        consulta += " WHERE cargo = :cargo GROUP BY cargo"
        params = {"cargo": cargo}
    else:
        consulta += " GROUP BY cargo"
        params = {}

    df = pd.read_sql(text(consulta), engine, params=params)
    return jsonify(df.to_dict(orient="records"))

# INICIAR SERVIDOR
if __name__ == "__main__":
    app.run(debug=True)
