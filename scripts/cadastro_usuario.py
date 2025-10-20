from sqlalchemy import create_engine, text
from werkzeug.security import generate_password_hash

# Conexão com o banco
engine = create_engine("mysql+pymysql://root:Pipi080122@localhost/sistema_rh")

# Dados do novo usuário
nome = input("Nome completo: ")
email = input("E-mail: ")
senha = input("Senha: ")
tipo = input("Tipo de usuário (admin ou funcionario): ").lower()

# Gerar hash da senha
senha_hash = generate_password_hash(senha)

# Inserir no banco com segurança
query = text("""
    INSERT INTO usuarios (nome, email, senha_hash, tipo)
    VALUES (:nome, :email, :senha_hash, :tipo)
""")

with engine.connect() as conn:
    conn.execute(query, {
        "nome": nome,
        "email": email,
        "senha_hash": senha_hash,
        "tipo": tipo
    })
    print(f"✅ Usuário '{nome}' cadastrado com sucesso!")
