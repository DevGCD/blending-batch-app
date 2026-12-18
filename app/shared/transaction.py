"""Sesión y transacción por petición (spec F0-03, D-1; plan PL-5).

Un router que use la base se declara con ``APIRouter(route_class=TransactionalRoute)`` y sus
rutas, con ``def``, piden la sesión con ``Depends(get_session)``. Quien la usa no llama a
``commit``. Las respuestas en flujo y las tareas en segundo plano con base quedan fuera.
"""

import logging
from collections.abc import Callable, Coroutine
from typing import Any

import anyio
from fastapi import Request, Response
from fastapi.routing import APIRoute
from sqlalchemy.orm import Session
from starlette.concurrency import run_in_threadpool

logger = logging.getLogger(__name__)

_STATE = "request_transaction"


class _RequestTransaction:
    """Sesión de una petición; no existe hasta que algo la pide."""

    def __init__(self) -> None:
        self.session: Session | None = None


def get_session(request: Request) -> Session:
    """Sesión de la petición. Fuera de una ruta transaccional falla antes de crear nada."""
    transaction = getattr(request.state, _STATE, None)
    if transaction is None:
        raise RuntimeError("get_session solo puede usarse en una ruta TransactionalRoute.")
    if transaction.session is None:
        transaction.session = request.app.state.database.new_session()
    return transaction.session


class TransactionalRoute(APIRoute):
    """Confirma o revierte con la respuesta ya construida y todavía sin enviar.

    Con una respuesta menor que 400 confirma; si el ``commit`` falla, el error se propaga y la
    petición termina en 500. Con una excepción o una respuesta 400 o superior revierte.
    """

    def get_route_handler(self) -> Callable[[Request], Coroutine[Any, Any, Response]]:
        handler = super().get_route_handler()

        async def handle(request: Request) -> Response:
            transaction = _RequestTransaction()
            setattr(request.state, _STATE, transaction)
            try:
                response = await handler(request)
                if transaction.session is not None:
                    if response.status_code < 400:
                        await run_in_threadpool(transaction.session.commit)
                    else:
                        await _release(transaction.session.rollback)
                return response
            except BaseException:
                if transaction.session is not None:
                    await _release(transaction.session.rollback)
                raise
            finally:
                setattr(request.state, _STATE, None)
                if transaction.session is not None:
                    await _release(transaction.session.close)

        return handle


async def _release(operation: Callable[[], None]) -> None:
    """``rollback`` o ``close``: se ejecuta aunque la petición se cancele.

    Su fallo se registra sin detalles y no sustituye al resultado de la petición: ni oculta el
    error original ni convierte en error una petición ya confirmada.
    """
    with anyio.CancelScope(shield=True):
        try:
            await run_in_threadpool(operation)
        except Exception as error:
            logger.error(
                "Falló %s de la sesión de la petición (%s).",
                getattr(operation, "__name__", "la liberación"),
                type(error).__name__,
            )
