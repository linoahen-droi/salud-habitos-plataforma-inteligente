"""Gestión de usuarios con hash PBKDF2-HMAC-SHA256 y persistencia JSON."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import hmac
import json
from pathlib import Path
import secrets
from typing import Any


RUTA_USUARIOS = Path("data/usuarios.json")
ITERACIONES = 120_000

CUENTAS_DEMO = (
    {"usuario": "admin", "contrasena": "Salud2026!", "nombre_completo": "Administrador Salud", "correo": "admin@salud.edu", "rol": "Administrador"},
    {"usuario": "estudiante", "contrasena": "Habitos2026!", "nombre_completo": "Estudiante Demo", "correo": "estudiante@salud.edu", "rol": "Estudiante"},
    {"usuario": "docente", "contrasena": "Evaluacion2026!", "nombre_completo": "Docente Evaluador", "correo": "docente@salud.edu", "rol": "Evaluador"},
)


@dataclass(frozen=True)
class UsuarioSesion:
    """Usuario autenticado en la sesión del panel."""

    usuario: str
    nombre_completo: str
    rol: str
    correo: str


def _hashear(contrasena: str, sal_hex: str | None = None) -> tuple[str, str]:
    sal = bytes.fromhex(sal_hex) if sal_hex else secrets.token_bytes(16)
    derivado = hashlib.pbkdf2_hmac("sha256", contrasena.encode("utf-8"), sal, ITERACIONES)
    return sal.hex(), derivado.hex()


def _verificar(contrasena: str, sal_hex: str, hash_guardado: str) -> bool:
    try:
        _, calculado = _hashear(contrasena, sal_hex)
    except ValueError:
        return False
    return hmac.compare_digest(calculado, hash_guardado)


class GestorUsuarios:
    """Registro, persistencia y autenticación de usuarios."""

    def __init__(self, ruta: str | Path = RUTA_USUARIOS) -> None:
        self.ruta = Path(ruta)
        self._asegurar()

    def _asegurar(self) -> None:
        self.ruta.parent.mkdir(parents=True, exist_ok=True)
        if self.ruta.exists():
            return
        registros: dict[str, dict[str, Any]] = {}
        for cuenta in CUENTAS_DEMO:
            sal, hash_val = _hashear(cuenta["contrasena"])
            registros[cuenta["usuario"]] = {
                **{k: v for k, v in cuenta.items() if k != "contrasena"},
                "salt": sal,
                "hash": hash_val,
            }
        self._guardar(registros)

    def _cargar(self) -> dict[str, dict[str, Any]]:
        self._asegurar()
        try:
            datos = json.loads(self.ruta.read_text(encoding="utf-8"))
            return datos if isinstance(datos, dict) else {}
        except (OSError, json.JSONDecodeError):
            return {}

    def _guardar(self, usuarios: dict[str, dict[str, Any]]) -> None:
        self.ruta.write_text(json.dumps(usuarios, indent=2, ensure_ascii=False), encoding="utf-8")

    def autenticar(self, usuario: str, contrasena: str) -> UsuarioSesion | None:
        """Valida credenciales y devuelve la sesión o None."""
        clave = usuario.strip().lower()
        if not clave or not contrasena:
            return None
        registro = self._cargar().get(clave)
        if not registro or not _verificar(contrasena, registro.get("salt", ""), registro.get("hash", "")):
            return None
        return UsuarioSesion(clave, registro.get("nombre_completo", clave), registro.get("rol", "Estudiante"), registro.get("correo", ""))

    def registrar(self, usuario: str, nombre_completo: str, correo: str, contrasena: str, rol: str = "Estudiante") -> tuple[bool, str]:
        """Registra un usuario nuevo validando duplicados y longitud."""
        clave = usuario.strip().lower()
        nombre = nombre_completo.strip()
        if len(clave) < 3 or not clave.replace("_", "").replace(".", "").isalnum():
            return False, "El usuario debe tener al menos 3 caracteres alfanuméricos."
        if not nombre:
            return False, "Ingresa tu nombre completo."
        if len(contrasena) < 6:
            return False, "La contraseña debe tener al menos 6 caracteres."
        usuarios = self._cargar()
        if clave in usuarios:
            return False, f"El usuario '{clave}' ya existe."
        sal, hash_val = _hashear(contrasena)
        usuarios[clave] = {
            "usuario": clave,
            "nombre_completo": nombre,
            "correo": correo.strip() or f"{clave}@salud.edu",
            "rol": rol,
            "salt": sal,
            "hash": hash_val,
        }
        self._guardar(usuarios)
        return True, f"Cuenta '{clave}' creada correctamente."

    @staticmethod
    def obtener_cuentas_demo() -> list[dict[str, str]]:
        """Devuelve las credenciales públicas de demostración."""
        return [{"usuario": c["usuario"], "contrasena": c["contrasena"], "rol": c["rol"], "nombre_completo": c["nombre_completo"]} for c in CUENTAS_DEMO]
