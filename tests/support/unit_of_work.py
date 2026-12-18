"""Frontera de transacción de las pruebas con base (plan PL-9).

Misma semántica que ``TransactionalRoute``: confirma si el bloque termina bien y revierte con una
excepción, que se propaga. La sesión se cierra siempre; el motor lo libera la base temporal antes
de eliminarla.
"""

from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy import Engine
from sqlalchemy.orm import Session

from tests.support.temp_database import TemporaryDatabase


def shared_engine(database: TemporaryDatabase) -> Engine:
    """Un único motor por base temporal: no se acumulan conexiones ociosas entre usos."""
    return database.engines[0] if database.engines else database.create_engine()


@contextmanager
def unit_of_work(database: TemporaryDatabase) -> Iterator[Session]:
    session = Session(shared_engine(database), close_resets_only=False)
    try:
        yield session
        session.commit()
    except BaseException:
        session.rollback()
        raise
    finally:
        session.close()
