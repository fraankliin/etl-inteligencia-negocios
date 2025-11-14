
import pandas as pd
import logging


logger = logging.getLogger(__name__)
def transform_data(dfs):
    """
    Aplica transformaciones y cálculos de KPIs sobre los DataFrames extraídos.
    Retorna un diccionario con los KPIs generados.
    """

    resultados = {}
    logger.info("Iniciando proceso de transformación y cálculo de KPIs...")

    # ======================================
    # FUNCIONES DE APOYO
    # ======================================

    def ensure_datetime(df, columns):
        for col in columns:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors='coerce')
        return df

    def clean_text(df, columns):
        for col in columns:
            if col in df.columns:
                df[col] = df[col].astype(str).str.lower().str.strip()
        return df

    # ======================================
    # LIMPIEZAS Y CONVERSIONES INICIALES
    # ======================================
    travel = dfs.get("travel")
    driver = dfs.get("driver")
    payment = dfs.get("payment")
    user = dfs.get("User")

    logger.info(f"Tablas recibidas: {list(dfs.keys())}")

    # Fechas a tipo datetime
    travel = ensure_datetime(travel, ["request_date", "start_date", "finish_date"])
    payment = ensure_datetime(payment, ["fecha_pago"])
    user = ensure_datetime(user, ["registration_date"])
    driver = ensure_datetime(driver, ["registration_date", "join_date"])

    # Normalización de texto
    travel = clean_text(travel, ["travel_state"])
    payment = clean_text(payment, ["estado_pago"])
    driver = clean_text(driver, ["state", "city"])
    user = clean_text(user, ["city"])

    logger.info("Limpieza y normalización de datos completada.")

    # ======================================
    # KPI 1 y 2: TIEMPOS (TRAVEL)
    # ======================================
    logger.info("Calculando KPIs de tiempo (espera y duración)...")

    travel["tiempo_espera_min"] = (
        (travel["start_date"] - travel["request_date"]).dt.total_seconds() / 60
    ).fillna(0)

    travel["duracion_min"] = (
        (travel["finish_date"] - travel["start_date"]).dt.total_seconds() / 60
    ).fillna(0)

    resultados["kpi_tiempo_espera"] = pd.DataFrame({
        "kpi": ["Tiempo promedio de espera"],
        "valor": [round(travel["tiempo_espera_min"].mean(), 2)]
    })

    resultados["kpi_duracion_promedio"] = pd.DataFrame({
        "kpi": ["Duración promedio de viaje"],
        "valor": [round(travel["duracion_min"].mean(), 2)]
    })

    logger.info(f"Tiempo promedio de espera: {resultados['kpi_tiempo_espera']['valor'][0]} minutos")
    logger.info(f"Duración promedio de viaje: {resultados['kpi_duracion_promedio']['valor'][0]} minutos")

    # ======================================
    # KPI 3: TASA DE ACEPTACIÓN (DRIVER)
    # ======================================
    logger.info("Calculando tasa de aceptación de viajes por conductor...")

    driver["tasa_aceptacion"] = (
        driver["viajes_aceptados"] / driver["viajes_asignados"].replace(0, pd.NA)
    ) * 100
    driver["tasa_aceptacion"] = driver["tasa_aceptacion"].fillna(0).round(2)
    resultados["kpi_tasa_aceptacion"] = driver[["driver_id", "tasa_aceptacion"]]

    tasa_media = round(driver["tasa_aceptacion"].mean(), 2)
    logger.info(f"Tasa promedio de aceptación: {tasa_media}%")

    # ======================================
    # KPI 4: VIAJES SIN INCIDENCIAS
    # ======================================
    logger.info("Calculando porcentaje de viajes sin incidencias...")

    travel["flag_sin_incidencia"] = travel["travel_state"].apply(
        lambda x: 1 if x == "completed" else 0
    )
    porcentaje_sin_incidencia = round(travel["flag_sin_incidencia"].mean() * 100, 2)
    resultados["kpi_viajes_sin_incidencias"] = pd.DataFrame({
        "kpi": ["% Viajes sin incidencias"],
        "valor": [porcentaje_sin_incidencia]
    })

    logger.info(f"% de viajes sin incidencias: {porcentaje_sin_incidencia}%")

    # ======================================
    # KPI 5: SATISFACCIÓN DEL CLIENTE
    # ======================================
    logger.info("Calculando satisfacción promedio del cliente...")

    resultados["kpi_satisfaccion_cliente"] = pd.DataFrame({
        "kpi": ["Rating promedio usuarios"],
        "valor": [round(travel["user_rating"].mean(), 2)]
    })
    logger.info(f"Rating promedio usuarios: {resultados['kpi_satisfaccion_cliente']['valor'][0]}")

    # ======================================
    # KPI 6: RETENCIÓN DE CLIENTES
    # ======================================
    logger.info("Calculando tasa de retención de clientes...")

    viajes_por_usuario = travel.groupby("user_id", as_index=False).size()
    viajes_por_usuario.rename(columns={"size": "num_viajes_realizados"}, inplace=True)
    retention = viajes_por_usuario.merge(
        user[["user_id", "num_viajes_usuario"]], on="user_id", how="left"
    )
    retention["tasa_retencion"] = (
        (retention["num_viajes_realizados"] / retention["num_viajes_usuario"].replace(0, pd.NA)) * 100
    ).fillna(0).round(2)
    resultados["kpi_tasa_retencion"] = retention[["user_id", "tasa_retencion"]]

    logger.info(f"Promedio tasa de retención: {retention['tasa_retencion'].mean():.2f}%")

    # ======================================
    # KPI 7 y 8: INGRESOS
    # ======================================
    logger.info("Calculando KPIs de ingresos (totales y promedio por conductor)...")

    payment["mes"] = payment["fecha_pago"].dt.month
    payment["anio"] = payment["fecha_pago"].dt.year

    ingresos_mensuales = (
        payment.groupby(["anio", "mes"], as_index=False)["monto"].sum()
        .rename(columns={"monto": "ingreso_total"})
    )
    resultados["kpi_ingresos_mensuales"] = ingresos_mensuales
    logger.info(f"Ingresos mensuales calculados: {len(ingresos_mensuales)} registros")

    ingreso_prom_conductor = (
        payment.groupby("driver_id", as_index=False)["monto"].mean()
        .rename(columns={"monto": "ingreso_promedio_conductor"})
    )
    resultados["kpi_ingreso_promedio_conductor"] = ingreso_prom_conductor
    logger.info(f"Ingreso promedio global por conductor: {ingreso_prom_conductor['ingreso_promedio_conductor'].mean():.2f}")

    # ======================================
    # CONTROL DE NAN/INF
    # ======================================
    logger.info("Limpiando valores infinitos y nulos finales...")

    for name, df in resultados.items():
        df = df.copy()
        df = df.replace([float("inf"), -float("inf")], 0)
        df = df.fillna(0)
        resultados[name] = df

    logger.info(f"Transformación completada. Total de KPIs generados: {len(resultados)}")

    return resultados