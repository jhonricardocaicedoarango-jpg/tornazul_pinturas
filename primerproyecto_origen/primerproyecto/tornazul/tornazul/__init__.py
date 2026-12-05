# PyMySQL es un conector MySQL escrito 100 % en Python: se instala con pip en
# Windows sin compiladores (mysqlclient a veces no trae instalador para las
# versiones más nuevas de Python). Aquí se registra como si fuera "MySQLdb",
# que es el nombre que busca Django.
try:
    import pymysql

    # Django exige mysqlclient >= 2.2.1; PyMySQL es compatible, solo se
    # declara la versión para pasar esa verificación.
    pymysql.version_info = (2, 2, 1, 'final', 0)
    pymysql.install_as_MySQLdb()
except ImportError:  # Si se instaló mysqlclient, se usa ese directamente.
    pass
