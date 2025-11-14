from modules import extract, transform, load
from utils.logger_config import setup_logging



def main():
    setup_logging()

    # Tablas a procesar
    tables = ["User", "driver", "travel", "payment", "driver_availability", "zone"]

    # 1. Extraer
    dfs = {table: extract.extract_table(table) for table in tables}

    # 2. Transformar (generar KPIs)
    resultados = transform.transform_data(dfs)

    # 3. Cargar (guardar en CSV)
    load.save_multiple(resultados)

if __name__ == '__main__':
    main()