#!/usr/bin/env python3
"""
Script mejorado para obtener datos detallados de Perú
Incluye departamentos, provincias, distritos y población
Fuente: jmcastagnetto/ubigeo-peru-aumentado + datos INEI
"""

import requests
import pandas as pd
import json
import time
import os

def download_ubigeo_data():
    """Descarga datos UBIGEO de distritos desde GitHub"""

    # URLs de los archivos CSV
    urls = {
        'distritos': 'https://raw.githubusercontent.com/jmcastagnetto/ubigeo-peru-aumentado/main/ubigeo_distrito.csv',
        'provincias': 'https://raw.githubusercontent.com/jmcastagnetto/ubigeo-peru-aumentado/main/ubigeo_provincia.csv',
        'departamentos': 'https://raw.githubusercontent.com/jmcastagnetto/ubigeo-peru-aumentado/main/ubigeo_departamento.csv'
    }

    dataframes = {}

    for key, url in urls.items():
        try:
            print(f"\nDescargando datos de {key}...")
            print(f"URL: {url}")

            response = requests.get(url, timeout=30)
            response.raise_for_status()

            # Guardar temporalmente
            temp_file = f'temp_{key}.csv'
            with open(temp_file, 'wb') as f:
                f.write(response.content)

            # Leer CSV
            df = pd.read_csv(temp_file, encoding='utf-8')
            os.remove(temp_file)

            print(f"✓ Datos de {key} descargados exitosamente")
            print(f"  Registros: {len(df)}")
            print(f"  Columnas: {list(df.columns)}")

            dataframes[key] = df

        except Exception as e:
            print(f"✗ Error descargando {key}: {e}")
            dataframes[key] = None

    return dataframes

def get_inei_population_estimates():
    """
    Obtiene estimaciones de población del INEI
    Estos son datos aproximados basados en proyecciones 2023-2024
    """

    # Datos de población por departamento (INEI 2024)
    # Fuente: Proyecciones de Población INEI
    departamento_poblacion = {
        'AMAZONAS': 426806,
        'ÁNCASH': 1180638,
        'ANCASH': 1180638,
        'APURÍMAC': 430736,
        'APURIMAC': 430736,
        'AREQUIPA': 1497438,
        'AYACUCHO': 668213,
        'CAJAMARCA': 1453711,
        'CALLAO': 1129854,
        'CUSCO': 1357075,
        'CUZCO': 1357075,
        'HUANCAVELICA': 365317,
        'HUÁNUCO': 760267,
        'HUANUCO': 760267,
        'ICA': 975182,
        'JUNÍN': 1361467,
        'JUNIN': 1361467,
        'LA LIBERTAD': 2016771,
        'LAMBAYEQUE': 1310785,
        'LIMA': 10628470,
        'LORETO': 1027559,
        'MADRE DE DIOS': 173811,
        'MOQUEGUA': 192740,
        'PASCO': 271904,
        'PIURA': 2047954,
        'PUNO': 1237997,
        'SAN MARTÍN': 899648,
        'SAN MARTIN': 899648,
        'TACNA': 370974,
        'TUMBES': 251521,
        'UCAYALI': 589110
    }

    return departamento_poblacion

def normalize_text(text):
    """Normaliza texto eliminando tildes y convirtiendo a mayúsculas"""
    if pd.isna(text):
        return text

    text = str(text).upper().strip()

    # Eliminar tildes
    replacements = {
        'Á': 'A', 'É': 'E', 'Í': 'I', 'Ó': 'O', 'Ú': 'U',
        'Ñ': 'N'  # Mantener Ñ
    }

    for old, new in replacements.items():
        text = text.replace(old, new)

    return text

def create_complete_dataset(dataframes, dept_poblacion):
    """Crea el dataset completo con todos los datos"""

    print("\n" + "="*60)
    print("PROCESANDO DATOS")
    print("="*60)

    # Departamentos solicitados
    departments_requested = [
        'AMAZONAS', 'ANCASH', 'APURIMAC', 'AREQUIPA', 'AYACUCHO',
        'CAJAMARCA', 'CALLAO', 'CUSCO', 'HUANCAVELICA', 'HUANUCO',
        'ICA', 'JUNIN', 'LA LIBERTAD', 'LAMBAYEQUE', 'LIMA',
        'LORETO', 'MADRE DE DIOS', 'MOQUEGUA', 'PASCO', 'PIURA',
        'PUNO', 'SAN MARTIN', 'TACNA', 'TUMBES', 'UCAYALI'
    ]

    df_distritos = dataframes.get('distritos')

    if df_distritos is None:
        print("✗ No hay datos de distritos disponibles")
        return None

    # Mostrar estructura del DataFrame
    print(f"\nEstructura de datos de distritos:")
    print(f"Columnas: {list(df_distritos.columns)}")
    print(f"\nPrimeras filas:")
    print(df_distritos.head())

    # Detectar columnas relevantes
    col_mapping = {}

    for col in df_distritos.columns:
        col_lower = str(col).lower()

        if 'departamento' in col_lower and 'departamento' not in col_mapping:
            col_mapping['departamento'] = col
        elif 'provincia' in col_lower and 'provincia' not in col_mapping:
            col_mapping['provincia'] = col
        elif 'distrito' in col_lower and 'distrito' not in col_mapping:
            col_mapping['distrito'] = col
        elif 'ubigeo' in col_lower and 'ubigeo' not in col_mapping:
            col_mapping['ubigeo'] = col
        elif 'poblacion' in col_lower or 'pob' in col_lower:
            col_mapping['poblacion'] = col
        elif 'altitud' in col_lower:
            col_mapping['altitud'] = col
        elif 'superficie' in col_lower:
            col_mapping['superficie'] = col
        elif 'latitud' in col_lower or 'lat' in col_lower:
            col_mapping['latitud'] = col
        elif 'longitud' in col_lower or 'lon' in col_lower:
            col_mapping['longitud'] = col

    print(f"\nColumnas mapeadas:")
    for key, value in col_mapping.items():
        print(f"  {key}: {value}")

    # Normalizar nombres de departamentos en el DataFrame
    if 'departamento' in col_mapping:
        df_distritos['departamento_norm'] = df_distritos[col_mapping['departamento']].apply(normalize_text)

    # Crear dataset final
    result_data = []

    for dept in departments_requested:
        dept_norm = normalize_text(dept)

        # Filtrar datos del departamento
        dept_data = df_distritos[df_distritos['departamento_norm'] == dept_norm]

        if len(dept_data) > 0:
            print(f"\n✓ {dept}: {len(dept_data)} distritos encontrados")

            # Obtener población del departamento
            dept_pop = dept_poblacion.get(dept_norm, 'N/A')

            # Agregar cada distrito
            for idx, row in dept_data.iterrows():
                record = {
                    'Departamento': dept,
                    'Provincia': row.get(col_mapping.get('provincia', 'provincia'), 'N/A'),
                    'Distrito': row.get(col_mapping.get('distrito', 'distrito'), 'N/A'),
                    'UBIGEO': row.get(col_mapping.get('ubigeo', 'ubigeo'), 'N/A'),
                    'Poblacion_Departamento': dept_pop,
                    'Poblacion_Distrito': row.get(col_mapping.get('poblacion', 'poblacion'), 'N/A'),
                    'Altitud_msnm': row.get(col_mapping.get('altitud', 'altitud'), 'N/A'),
                    'Superficie_km2': row.get(col_mapping.get('superficie', 'superficie'), 'N/A'),
                    'Latitud': row.get(col_mapping.get('latitud', 'latitud'), 'N/A'),
                    'Longitud': row.get(col_mapping.get('longitud', 'longitud'), 'N/A')
                }
                result_data.append(record)

        else:
            print(f"✗ {dept}: No se encontraron datos")
            # Agregar al menos el departamento
            result_data.append({
                'Departamento': dept,
                'Provincia': 'N/A',
                'Distrito': 'N/A',
                'UBIGEO': 'N/A',
                'Poblacion_Departamento': dept_poblacion.get(dept_norm, 'N/A'),
                'Poblacion_Distrito': 'N/A',
                'Altitud_msnm': 'N/A',
                'Superficie_km2': 'N/A',
                'Latitud': 'N/A',
                'Longitud': 'N/A'
            })

    # Crear DataFrame final
    final_df = pd.DataFrame(result_data)

    return final_df

def create_summary_by_department(df):
    """Crea un resumen agregado por departamento"""

    summary_data = []

    for dept in df['Departamento'].unique():
        dept_data = df[df['Departamento'] == dept]

        num_provincias = dept_data['Provincia'].nunique()
        num_distritos = len(dept_data)
        poblacion_dept = dept_data['Poblacion_Departamento'].iloc[0] if len(dept_data) > 0 else 'N/A'

        summary_data.append({
            'Departamento': dept,
            'Numero_Provincias': num_provincias,
            'Numero_Distritos': num_distritos,
            'Poblacion_Total': poblacion_dept
        })

    summary_df = pd.DataFrame(summary_data)
    return summary_df

def main():
    """Función principal"""

    print("="*60)
    print("SCRIPT DE EXTRACCIÓN DE DATOS DE PERÚ - V2")
    print("Departamentos, Provincias, Distritos y Población")
    print("Fuente: GitHub ubigeo-peru-aumentado + INEI")
    print("="*60)

    # 1. Descargar datos UBIGEO
    dataframes = download_ubigeo_data()

    # 2. Obtener datos de población
    dept_poblacion = get_inei_population_estimates()

    # 3. Crear dataset completo
    df_completo = create_complete_dataset(dataframes, dept_poblacion)

    if df_completo is None:
        print("\n✗ No se pudo crear el dataset")
        return

    # 4. Crear resumen por departamento
    df_summary = create_summary_by_department(df_completo)

    # 5. Guardar resultados
    print("\n" + "="*60)
    print("GUARDANDO RESULTADOS")
    print("="*60)

    # Guardar dataset completo
    output_file_complete = 'peru_departamentos_poblacion_completo.csv'
    df_completo.to_csv(output_file_complete, index=False, encoding='utf-8-sig')
    print(f"\n✓ Dataset completo guardado: {output_file_complete}")
    print(f"  Total de registros: {len(df_completo)}")

    # Guardar resumen
    output_file_summary = 'peru_departamentos_resumen.csv'
    df_summary.to_csv(output_file_summary, index=False, encoding='utf-8-sig')
    print(f"\n✓ Resumen guardado: {output_file_summary}")
    print(f"  Total de departamentos: {len(df_summary)}")

    # 6. Mostrar estadísticas
    print("\n" + "="*60)
    print("ESTADÍSTICAS")
    print("="*60)

    print(f"\nDepartamentos procesados: {df_completo['Departamento'].nunique()}")
    print(f"Provincias totales: {df_completo['Provincia'].nunique()}")
    print(f"Distritos totales: {len(df_completo)}")

    # Mostrar resumen por departamento
    print("\n" + "="*60)
    print("RESUMEN POR DEPARTAMENTO")
    print("="*60)
    print(df_summary.to_string(index=False))

    # Mostrar muestra de datos completos
    print("\n" + "="*60)
    print("MUESTRA DE DATOS COMPLETOS (primeros 10 registros)")
    print("="*60)
    print(df_completo.head(10).to_string(index=False))

    print(f"\n✓ Proceso completado exitosamente!")

if __name__ == "__main__":
    main()
