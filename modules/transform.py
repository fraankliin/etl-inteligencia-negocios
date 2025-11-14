import pandas as pd
import logging

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


def transform_data(dfs):
    """
    Limpia y transforma los datos operacionales para crear tablas analíticas limpias.
    Tolera variaciones en nombres de columnas y retorna DataFrames listos para exportar.
    """

    resultados = {}
    logger.info("Iniciando proceso de transformación de datos operacionales...")

    # ======================================
    # FUNCIONES AUXILIARES
    # ======================================
    def ensure_datetime(df, columns):
        for col in columns:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors="coerce")
        return df

    def clean_text(df, columns):
        for col in columns:
            if col in df.columns:
                df[col] = df[col].astype(str).str.lower().str.strip()
        return df

    # ======================================
    # 1️ USER
    # ======================================
    user = dfs.get("User")
    if user is not None:
        logger.info("👤 Limpiando tabla 'User'...")
        logger.info(f"Columnas detectadas en 'User': {user.columns.tolist()}")

        rename_map = {}
        if "usuario_id" in user.columns:
            rename_map["usuario_id"] = "id_usuario"
        elif "user_id" in user.columns:
            rename_map["user_id"] = "id_usuario"

        rename_map.update({
            "name": "nombre",
            "gender": "genero",
            "age": "edad",
            "city": "ciudad",
            "registration_date": "fecha_registro",
        })

        user = ensure_datetime(user, ["registration_date"])
        user = clean_text(user, ["name", "city", "gender"])
        user_limpio = user.rename(columns=rename_map)

        columnas_finales = [c for c in ["id_usuario", "nombre", "genero", "edad", "ciudad", "fecha_registro", "num_viajes_usuario"] if c in user_limpio.columns]
        user_limpio = user_limpio[columnas_finales]

        resultados["user_limpio"] = user_limpio
        logger.info(f"'User' lista ({len(user_limpio)} filas, columnas: {columnas_finales})")

    # ======================================
    # 2️ DRIVER
    # ======================================
    driver = dfs.get("driver")
    if driver is not None:
        logger.info("Limpiando tabla 'driver'...")
        logger.info(f"Columnas detectadas en 'driver': {driver.columns.tolist()}")

        rename_map = {}
        if "driver_id" in driver.columns:
            rename_map["driver_id"] = "id_driver"
        elif "conductor_id" in driver.columns:
            rename_map["conductor_id"] = "id_driver"

        rename_map.update({
            "name": "nombre",
            "city": "ciudad",
            "license": "licencia",
        })

        driver = ensure_datetime(driver, ["registration_date", "join_date"])
        driver = clean_text(driver, ["name", "city", "state"])

        # Calcular tasa de aceptación
        if "viajes_asignados" in driver.columns and "viajes_aceptados" in driver.columns:
            driver["tasa_aceptacion"] = (
                driver["viajes_aceptados"] / driver["viajes_asignados"].replace(0, pd.NA)
            ).fillna(0).round(2) * 100
        else:
            driver["tasa_aceptacion"] = 0

        driver_limpio = driver.rename(columns=rename_map)

        columnas_finales = [c for c in ["id_driver", "nombre", "ciudad", "licencia", "viajes_aceptados", "viajes_asignados", "tasa_aceptacion"] if c in driver_limpio.columns]
        driver_limpio = driver_limpio[columnas_finales]

        resultados["driver_limpio"] = driver_limpio
        logger.info(f"'driver' lista ({len(driver_limpio)} filas, columnas: {columnas_finales})")

    # ======================================
    # 3️ DRIVER_AVAILABILITY
    # ======================================
    availability = dfs.get("driver_availability")
    if availability is not None:
        logger.info("Limpiando tabla 'driver_availability'...")
        logger.info(f"Columnas detectadas: {availability.columns.tolist()}")

        rename_map = {}
        if "conductor_id" in availability.columns:
            rename_map["conductor_id"] = "id_driver"
        elif "driver_id" in availability.columns:
            rename_map["driver_id"] = "id_driver"

        rename_map.update({
            "date": "fecha",
            "availability_status": "estado_disponibilidad",
        })

        availability = ensure_datetime(availability, ["date", "hora_inicio_turno", "hora_fin_turno"])
        availability = clean_text(availability, ["availability_status"])

        availability_limpio = availability.rename(columns=rename_map)
        columnas_finales = [c for c in ["id_driver", "fecha", "estado_disponibilidad", "hora_inicio_turno", "hora_fin_turno"] if c in availability_limpio.columns]
        availability_limpio = availability_limpio[columnas_finales]

        resultados["driver_availability_limpio"] = availability_limpio
        logger.info(f"'driver_availability' lista ({len(availability_limpio)} filas, columnas: {columnas_finales})")

    # ======================================
    # 4️ TRAVEL
    # ======================================
    travel = dfs.get("travel")
    if travel is not None:
        logger.info("Limpiando tabla 'travel'...")
        logger.info(f"Columnas detectadas: {travel.columns.tolist()}")

        rename_map = {
            "travel_id": "id_viaje",
            "usuario_id": "id_usuario" if "usuario_id" in travel.columns else None,
            "user_id": "id_usuario" if "user_id" in travel.columns else None,
            "driver_id": "id_conductor",
            "request_date": "hora_solicitud",
            "start_date": "hora_inicio",
            "finish_date": "hora_fin",
            "travel_state": "estado_viaje",
            "user_rating": "calificacion",
        }
        rename_map = {k: v for k, v in rename_map.items() if v is not None}

        travel = ensure_datetime(travel, ["request_date", "start_date", "finish_date"])
        travel = clean_text(travel, ["travel_state"])

        # Columnas derivadas
        if "start_date" in travel.columns and "request_date" in travel.columns:
            travel["tiempo_espera_min"] = (travel["start_date"] - travel["request_date"]).dt.total_seconds() / 60
        else:
            travel["tiempo_espera_min"] = 0

        if "finish_date" in travel.columns and "start_date" in travel.columns:
            travel["duracion_min"] = (travel["finish_date"] - travel["start_date"]).dt.total_seconds() / 60
        else:
            travel["duracion_min"] = 0

        travel["flag_sin_incidencia"] = travel.get("travel_state", "").apply(lambda x: 1 if str(x).lower() == "completed" else 0)

        travel_limpio = travel.rename(columns=rename_map)
        columnas_finales = [c for c in ["id_viaje", "id_usuario", "id_conductor", "hora_solicitud", "hora_inicio", "hora_fin", "tiempo_espera_min", "duracion_min", "estado_viaje", "flag_sin_incidencia", "calificacion"] if c in travel_limpio.columns]
        travel_limpio = travel_limpio[columnas_finales]

        resultados["travel_limpio"] = travel_limpio
        logger.info(f"'travel' lista ({len(travel_limpio)} filas, columnas: {columnas_finales})")

    # ======================================
    # 5️ PAYMENT
    # ======================================
    payment = dfs.get("payment")
    if payment is not None:
        logger.info("Limpiando tabla 'payment'...")
        logger.info(f"Columnas detectadas: {payment.columns.tolist()}")

        rename_map = {}
        if "payment_id" in payment.columns:
            rename_map["payment_id"] = "id_pago"
        if "travel_id" in payment.columns:
            rename_map["travel_id"] = "id_viaje"
        if "driver_id" in payment.columns:
            rename_map["driver_id"] = "id_conductor"

        payment = ensure_datetime(payment, ["fecha_pago"])
        payment["mes"] = payment["fecha_pago"].dt.month
        payment["año"] = payment["fecha_pago"].dt.year
        payment["ingreso_conductor"] = payment["monto"]

        payment_limpio = payment.rename(columns=rename_map)
        columnas_finales = [c for c in ["id_pago", "id_viaje", "id_conductor", "monto", "fecha_pago", "mes", "año", "ingreso_conductor"] if c in payment_limpio.columns]
        payment_limpio = payment_limpio[columnas_finales]

        resultados["payment_limpio"] = payment_limpio
        logger.info(f"'payment' lista ({len(payment_limpio)} filas, columnas: {columnas_finales})")

    # ======================================
    # 6️ ZONE
    # ======================================
    zone = dfs.get("zone")
    if zone is not None:
        logger.info("🗺 Limpiando tabla 'zone'...")
        logger.info(f"Columnas detectadas: {zone.columns.tolist()}")

        rename_map = {}
        if "zone_id" in zone.columns:
            rename_map["zone_id"] = "id_zona"
        if "name" in zone.columns:
            rename_map["name"] = "nombre_zona"

        zone = clean_text(zone, ["nombre_zona", "ciudad"])
        zone_limpio = zone.rename(columns=rename_map)

        columnas_finales = [c for c in ["id_zona", "nombre_zona", "ciudad", "demanda_promedio", "oferta_promedio"] if c in zone_limpio.columns]
        zone_limpio = zone_limpio[columnas_finales]

        resultados["zone_limpio"] = zone_limpio
        logger.info(f"'zone' lista ({len(zone_limpio)} filas, columnas: {columnas_finales})")

    # ======================================
    # LIMPIEZA FINAL GENERAL
    # ======================================
    for name, df in resultados.items():
        df = df.copy().replace([float("inf"), -float("inf")], 0).fillna(0)
        resultados[name] = df

    logger.info(f"Transformación completada: {len(resultados)} tablas limpias generadas.")
    return resultados