import os
import hmac
import hashlib
import streamlit as st
from services.database import get_connection

def _hash_password(password: str, salt: bytes) -> str:
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100_000)
    return dk.hex()

def register_user(username: str, full_name: str, password: str, master_code: str) -> tuple[bool, str]:
    expected_code = st.secrets.get("MASTER_INVITE_CODE", "Missaglia2026!")
    if not hmac.compare_digest(master_code.strip(), expected_code):
        return False, "Código de convite inválido. Cadastro restrito ao proprietário."

    if len(password) < 8:
        return False, "A senha deve ter no mínimo 8 caracteres."

    salt = os.urandom(16)
    pwd_hash = _hash_password(password, salt)

    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO users (username, full_name, password_hash, salt) VALUES (?, ?, ?, ?)",
            (username.strip().lower(), full_name.strip(), pwd_hash, salt.hex())
        )
        conn.commit()
        return True, "Usuário cadastrado com sucesso! Faça login para continuar."
    except Exception:
        return False, "Este nome de usuário já está em uso."

def authenticate_user(username: str, password: str) -> dict | None:
    conn = get_connection()
    cursor = conn.execute(
        "SELECT id, username, full_name, password_hash, salt FROM users WHERE username = ?",
        (username.strip().lower(),)
    )
    row = cursor.fetchone()
    if not row:
        return None

    user_id, uname, full_name, stored_hash, salt_hex = row
    candidate_hash = _hash_password(password, bytes.fromhex(salt_hex))

    if hmac.compare_digest(candidate_hash, stored_hash):
        return {"id": user_id, "username": uname, "full_name": full_name, "role": "admin"}
    return None

