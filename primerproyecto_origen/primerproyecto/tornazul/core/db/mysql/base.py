"""
Backend MySQL compatible con XAMPP.

XAMPP 8.2 trae MariaDB 10.4, pero Django 6.x exige MariaDB 10.11 o superior y
da por hecho funciones que 10.4 no tiene. Sin este backend, `migrate` falla con
"MariaDB 10.x or later is required" o con errores de sintaxis en "RETURNING".

Este backend es el de Django, pero:
  * no bloquea la conexión por la versión, y
  * si detecta una MariaDB anterior a 10.5, desactiva solo lo que esa versión
    no soporta y usa la sintaxis antigua equivalente.

Con MySQL 8 o MariaDB 10.5+ se comporta igual que 'django.db.backends.mysql'.
"""
from django.db.backends.mysql import base, features, schema
from django.utils.functional import cached_property


def _mariadb_antigua(connection):
    """MariaDB anterior a 10.5 (la de XAMPP es 10.4)."""
    return connection.mysql_is_mariadb and connection.mysql_version < (10, 5, 2)


class DatabaseFeatures(features.DatabaseFeatures):
    @cached_property
    def can_return_columns_from_insert(self):
        # INSERT ... RETURNING existe desde MariaDB 10.5
        if _mariadb_antigua(self.connection):
            return False
        return super().can_return_columns_from_insert

    @property
    def can_return_rows_from_bulk_insert(self):
        return self.can_return_columns_from_insert

    @cached_property
    def has_native_uuid_field(self):
        # El tipo UUID existe desde MariaDB 10.7
        if self.connection.mysql_is_mariadb and self.connection.mysql_version < (10, 7):
            return False
        return super().has_native_uuid_field

    @cached_property
    def can_rename_index(self):
        # ALTER TABLE ... RENAME INDEX existe desde MariaDB 10.5.2
        return not _mariadb_antigua(self.connection)


class DatabaseSchemaEditor(schema.DatabaseSchemaEditor):
    @property
    def sql_rename_column(self):
        # ALTER TABLE ... RENAME COLUMN existe desde MariaDB 10.5.2;
        # antes se usaba CHANGE con la definición completa de la columna.
        if _mariadb_antigua(self.connection):
            return 'ALTER TABLE %(table)s CHANGE %(old_column)s %(new_column)s %(type)s'
        return super().sql_rename_column


class DatabaseWrapper(base.DatabaseWrapper):
    features_class = DatabaseFeatures
    SchemaEditorClass = DatabaseSchemaEditor

    def check_database_version_supported(self):
        pass
