"""Enganches para que el proyecto aísle la contabilidad por tienda.

El paquete no sabe qué es una tienda. El proyecto que lo usa puede instalar aquí
sus funciones para que las consultas de cuentas, asientos, compras, empleados y
documentos queden acotadas a la tienda activa, y para que los servicios de
contabilización trabajen en el contexto de la tienda del documento.

Sin enganches instalados todo funciona como contabilidad de un solo negocio.
"""

from __future__ import annotations

from contextlib import nullcontext
from functools import wraps
from typing import Any, Callable, Optional

__all__ = [
    "configurar",
    "contexto_de",
    "filtrar_clientes",
    "filtrar_comprobantes",
    "filtrar_consulta",
    "filtrar_documentos",
    "pertenece",
    "usa_contexto",
]


#: (consulta, modelo) -> consulta acotada a la tienda activa.
_filtrar_consulta: Optional[Callable[[Any, Any], Any]] = None
#: (consulta de Factura/Nota/Retención) -> consulta acotada.
_filtrar_documentos: Optional[Callable[[Any], Any]] = None
#: (consulta de ComprobanteEmitido) -> consulta acotada.
_filtrar_comprobantes: Optional[Callable[[Any], Any]] = None
#: (consulta de Cliente) -> consulta acotada.
_filtrar_clientes: Optional[Callable[[Any], Any]] = None
#: (objeto, tipo) -> gestor de contexto con la tienda del objeto.
_contexto_de: Optional[Callable[[Any, str], Any]] = None
#: (objeto, modelo) -> tienda del objeto, o None.
_tienda_de: Optional[Callable[[Any, Any], Any]] = None
#: (objeto, modelo) -> ¿es de la tienda activa?
_pertenece: Optional[Callable[[Any, Any], bool]] = None


def configurar(
    *,
    filtrar_consulta: Optional[Callable[[Any, Any], Any]] = None,
    filtrar_documentos: Optional[Callable[[Any], Any]] = None,
    filtrar_comprobantes: Optional[Callable[[Any], Any]] = None,
    filtrar_clientes: Optional[Callable[[Any], Any]] = None,
    contexto_de: Optional[Callable[[Any, str], Any]] = None,
    tienda_de: Optional[Callable[[Any, Any], Any]] = None,
    pertenece: Optional[Callable[[Any, Any], bool]] = None,
) -> None:
    """Instala las funciones de la tienda (las llama ``multitienda`` al arrancar)."""
    global _filtrar_consulta, _filtrar_documentos, _filtrar_comprobantes
    global _filtrar_clientes, _contexto_de, _tienda_de
    if filtrar_consulta is not None:
        _filtrar_consulta = filtrar_consulta
    if filtrar_documentos is not None:
        _filtrar_documentos = filtrar_documentos
    if filtrar_comprobantes is not None:
        _filtrar_comprobantes = filtrar_comprobantes
    if filtrar_clientes is not None:
        _filtrar_clientes = filtrar_clientes
    if contexto_de is not None:
        _contexto_de = contexto_de
    if tienda_de is not None:
        _tienda_de = tienda_de
    if pertenece is not None:
        _pertenece = pertenece


def filtrar_consulta(consulta: Any, modelo: Any) -> Any:
    """La consulta de un modelo de la contabilidad, acotada a la tienda activa."""
    if _filtrar_consulta is None:
        return consulta
    return _filtrar_consulta(consulta, modelo)


def filtrar_documentos(consulta: Any) -> Any:
    """Una consulta de comprobantes del SRI, acotada a la tienda activa."""
    if _filtrar_documentos is None:
        return consulta
    return _filtrar_documentos(consulta)


def filtrar_comprobantes(consulta: Any) -> Any:
    """Una consulta de ``ComprobanteEmitido``, acotada a la tienda activa."""
    if _filtrar_comprobantes is None:
        return consulta
    return _filtrar_comprobantes(consulta)


def filtrar_clientes(consulta: Any) -> Any:
    """Una consulta de clientes/proveedores, acotada a la tienda activa."""
    if _filtrar_clientes is None:
        return consulta
    return _filtrar_clientes(consulta)


def contexto_de(objeto: Any, tipo: str = "") -> Any:
    """Gestor de contexto con la tienda a la que pertenece el objeto."""
    if _contexto_de is None:
        return nullcontext()
    return _contexto_de(objeto, tipo)


def tienda_de(objeto: Any, modelo: Any = None) -> Any:
    """La tienda a la que pertenece un objeto, si el proyecto lo sabe."""
    if _tienda_de is None:
        return None
    return _tienda_de(objeto, modelo)


def pertenece(objeto: Any, modelo: Any = None) -> bool:
    """Si el objeto es de la tienda activa (o no hay tienda activa)."""
    if _pertenece is None:
        return True
    return _pertenece(objeto, modelo)


def usa_contexto(tipo: str = "") -> Callable:
    """Decora una función que recibe primero el documento/objeto a contabilizar."""

    def decorar(funcion: Callable) -> Callable:
        @wraps(funcion)
        def envuelta(objeto: Any, *args: Any, **kwargs: Any) -> Any:
            with contexto_de(objeto, tipo):
                return funcion(objeto, *args, **kwargs)

        return envuelta

    return decorar
