"""Reference-only mapping of the ``USR_USER`` table owned by pf-svc-user / pf-db.

pf-svc-income never reads or writes ``USR_USER``. The table is declared (id
only) so the ``USER_ID`` foreign keys of the income tables resolve in the ORM
metadata; without it SQLAlchemy cannot flush rows of such tables with
relationships (``NoReferencedTableError``). The schema stays owned by pf-db.
"""

from sqlalchemy import BigInteger, Column, Table

from payroll.infrastructure.db.base import Base

USER_TABLE = Table(
    "USR_USER",
    Base.metadata,
    Column("id", BigInteger, primary_key=True),
)
