from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from app.database import SessionLocal
from app.models import User
from passlib.context import CryptContext
from app.auth import criar_token, verificar_token

# 🔥 cria o app
app = FastAPI()

# 🔐 criptografia
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# 📦 modelo de entrada
class UserCreate(BaseModel):
    nome: str
    email: str
    senha: str


# 🔹 rota protegida
@app.get("/usuarios")
def listar_usuarios(token: dict = Depends(verificar_token)):
    db = SessionLocal()

    usuarios = db.query(User).all()

    db.close()
    return usuarios


# 🔹 cadastro
@app.post("/register")
def register(user: UserCreate):
    db = SessionLocal()

    # verifica se já existe
    usuario_existente = db.query(User).filter(User.email == user.email).first()

    if usuario_existente:
        db.close()
        raise HTTPException(status_code=400, detail="Email já cadastrado")

    # 🔐 corta senha (limite do bcrypt)
    senha = user.senha[:72]

    # 🔐 gera hash
    senha_hash = pwd_context.hash(senha)

    # cria usuário
    novo_usuario = User(
        nome=user.nome,
        email=user.email,
        senha=senha_hash
    )

    db.add(novo_usuario)
    db.commit()
    db.close()

    return {"mensagem": "Usuário cadastrado com sucesso"}


# 🔐 login
@app.post("/login")
def login(user: UserCreate):
    db = SessionLocal()

    usuario = db.query(User).filter(User.email == user.email).first()

    if not usuario:
        db.close()
        raise HTTPException(status_code=400, detail="Usuário não encontrado")

    # verifica senha
    if not pwd_context.verify(user.senha, usuario.senha):
        db.close()
        raise HTTPException(status_code=400, detail="Senha incorreta")

    # cria token
    token = criar_token({"sub": usuario.email})

    db.close()

    return {"access_token": token}