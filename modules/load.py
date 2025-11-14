
import os
import pandas as pd
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


def save_to_csv(name: str, df: pd.DataFrame, base_dir: str = "output"):

    os.makedirs(base_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{name.lower()}_{timestamp}.csv"
    filepath = os.path.join(base_dir, filename)

    try:
        df.to_csv(filepath, index=False, encoding="utf-8")
        logger.info(f"Archivo guardado: {filepath} ({len(df)} filas, columnas: {list(df.columns)})")
        return filepath

    except Exception as e:
        logger.error(f"Error guardando {name}: {e}")
        return None



def save_multiple(results: dict, base_dir: str = "C:/Users/frank/OneDrive/Documentos/development/Inteligencia_Negocios/output"):

    logger.info(f"Iniciando guardado múltiple de {len(results)} resultados en {base_dir}")

    archivos_guardados = []
    for name, df in results.items():
        if isinstance(df, pd.DataFrame):
            path = save_to_csv(name, df, base_dir)
            if path:
                archivos_guardados.append(path)
        else:
            logger.warning(f"El resultado '{name}' no es un DataFrame, se omite.")

    logger.info(f"Total de archivos guardados: {len(archivos_guardados)}")
    logger.info("Proceso de guardado múltiple completado correctamente.")
    return archivos_guardados
