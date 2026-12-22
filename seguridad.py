import bcrypt

RONDAS = 12  # factor de costo, como en la clase del 25-11


def cifrar_contrasena(contrasena: str) -> str:
    """Convierte la contraseña en un hash bcrypt (con sal) para guardarlo."""
    hash_en_bytes = bcrypt.hashpw(
        contrasena.encode("utf-8"), bcrypt.gensalt(rounds=RONDAS)
    )
    return hash_en_bytes.decode("utf-8")


def verificar_contrasena(contrasena: str, hash_guardado: str) -> bool:
    """Compara una contraseña con el hash guardado. Devuelve True o False."""
    return bcrypt.checkpw(contrasena.encode("utf-8"), hash_guardado.encode("utf-8"))