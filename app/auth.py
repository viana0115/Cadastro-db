from jose import jwt
from datetime import datetime
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

def verificar_token(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except:
        raise HTTPException(status_code=401, detail="Token inválido")

SECRET_KEY = "segredo_super_forte"
ALGORITHM = "HS256"

def criar_token(dados: dict):
    dados_copia = dados.copy()
    expiracao = datetime.utcnow() + timedelta(hours=1)

    dados_copia.update({"exp": expiracao})

    token = jwt.encode(dados_copia, SECRET_KEY, algorithm=ALGORITHM)

    return token