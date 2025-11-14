import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine
import os

load_dotenv()

DATABASE_URL = os.getenv('DATABASE_URL')
engine = create_engine(DATABASE_URL)

import logging

logger = logging.getLogger(__name__)

def extract_table(table_name):
    """Extrae una tabla completa de la base de datos PostgreSQL en Render"""
    query = f'SELECT * FROM "{table_name}";'
    df = pd.read_sql(query, engine)

    logger.info(f'Exraccion de la tabla: {table_name}')
    return df


