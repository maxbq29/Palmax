from fastapi import HTTPException


class ErrorNegocio(HTTPException):
    """Error de regla de negocio (400) con mensaje para el usuario."""

    def __init__(self, mensaje: str, status_code: int = 400):
        super().__init__(status_code=status_code, detail=mensaje)


def no_encontrado(que: str = "Registro"):
    return HTTPException(status_code=404, detail=f"{que} no encontrado")
