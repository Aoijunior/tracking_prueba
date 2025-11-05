#!/usr/bin/env python3
"""
Script final para crear dataset completo de Perú
Con estimaciones de población por distrito basadas en densidad y superficie
"""

import pandas as pd
import numpy as np

def load_existing_data():
    """Carga los datos ya descargados"""
    try:
        df = pd.read_csv('peru_departamentos_poblacion_completo.csv')
        print(f"✓ Datos cargados: {len(df)} registros")
        return df
    except Exception as e:
        print(f"✗ Error cargando datos: {e}")
        return None

def calculate_district_population(df):
    """
    Calcula estimación de población por distrito
    Usa: densidad de población * superficie
    """

    print("\nCalculando población estimada por distrito...")

    # Crear nueva columna para población estimada por distrito
    df['Poblacion_Distrito_Estimada'] = 'N/A'

    for idx, row in df.iterrows():
        try:
            # Obtener densidad y superficie
            densidad = row.get('Poblacion_Distrito', 'N/A')  # pob_densidad_2020
            superficie = row.get('Superficie_km2', 'N/A')

            # Verificar que ambos valores sean numéricos
            if densidad != 'N/A' and superficie != 'N/A':
                try:
                    densidad_num = float(densidad)
                    superficie_num = float(superficie)

                    # Calcular población estimada
                    poblacion_estimada = int(densidad_num * superficie_num)

                    df.at[idx, 'Poblacion_Distrito_Estimada'] = poblacion_estimada

                except:
                    pass

        except:
            continue

    return df

def enrich_data_from_github():
    """
    Descarga y procesa datos adicionales de GitHub para enriquecer el dataset
    """

    print("\nEnriqueciendo datos con información adicional...")

    try:
        # Descargar datos de distritos con población (si existe alguna fuente)
        url_distrito = 'https://raw.githubusercontent.com/jmcastagnetto/ubigeo-peru-aumentado/main/ubigeo_distrito.csv'

        df_github = pd.read_csv(url_distrito, encoding='utf-8')

        print(f"✓ Datos adicionales descargados: {len(df_github)} registros")

        return df_github

    except Exception as e:
        print(f"✗ Error descargando datos adicionales: {e}")
        return None

def merge_and_create_final_dataset():
    """Crea el dataset final combinando todas las fuentes"""

    print("="*60)
    print("CREANDO DATASET FINAL DE PERÚ")
    print("="*60)

    # Cargar datos existentes
    df_existing = load_existing_data()

    if df_existing is None:
        print("✗ No se pudieron cargar los datos existentes")
        return

    # Enriquecer con datos adicionales
    df_github = enrich_data_from_github()

    if df_github is not None:
        # El dataset de GitHub tiene datos de densidad de población
        # Vamos a recalcular la población por distrito

        print("\nProcesando datos de GitHub...")

        # Crear diccionario UBIGEO -> datos adicionales
        ubigeo_data = {}

        for _, row in df_github.iterrows():
            ubigeo_inei = str(int(row['inei'])) if pd.notna(row['inei']) else None

            if ubigeo_inei:
                # Obtener datos relevantes
                superficie = row.get('superficie', None)
                densidad = row.get('pob_densidad_2020', None)

                # Calcular población estimada si tenemos ambos datos
                poblacion_estimada = None
                if pd.notna(superficie) and pd.notna(densidad):
                    try:
                        poblacion_estimada = int(float(superficie) * float(densidad))
                    except:
                        pass

                ubigeo_data[ubigeo_inei] = {
                    'superficie': superficie if pd.notna(superficie) else 'N/A',
                    'densidad': densidad if pd.notna(densidad) else 'N/A',
                    'poblacion_estimada': poblacion_estimada if poblacion_estimada else 'N/A',
                    'altitud': row.get('altitude', 'N/A'),
                    'latitud': row.get('latitude', 'N/A'),
                    'longitud': row.get('longitude', 'N/A'),
                    'pct_pobreza': row.get('pct_pobreza_total', 'N/A'),
                    'idh': row.get('idh_2019', 'N/A')
                }

        # Actualizar datos en el dataframe existente
        print("\nActualizando dataset con información enriquecida...")

        # Como no tenemos UBIGEO completo en los datos existentes,
        # vamos a recrear el dataset desde GitHub directamente

        result_data = []

        departments_requested = [
            'AMAZONAS', 'ANCASH', 'APURIMAC', 'AREQUIPA', 'AYACUCHO',
            'CAJAMARCA', 'CALLAO', 'CUSCO', 'HUANCAVELICA', 'HUANUCO',
            'ICA', 'JUNIN', 'LA LIBERTAD', 'LAMBAYEQUE', 'LIMA',
            'LORETO', 'MADRE DE DIOS', 'MOQUEGUA', 'PASCO', 'PIURA',
            'PUNO', 'SAN MARTIN', 'TACNA', 'TUMBES', 'UCAYALI'
        ]

        # Datos de población departamental (INEI 2024)
        dept_poblacion = {
            'AMAZONAS': 426806, 'ANCASH': 1180638, 'APURIMAC': 430736,
            'AREQUIPA': 1497438, 'AYACUCHO': 668213, 'CAJAMARCA': 1453711,
            'CALLAO': 1129854, 'CUSCO': 1357075, 'HUANCAVELICA': 365317,
            'HUANUCO': 760267, 'ICA': 975182, 'JUNIN': 1361467,
            'LA LIBERTAD': 2016771, 'LAMBAYEQUE': 1310785, 'LIMA': 10628470,
            'LORETO': 1027559, 'MADRE DE DIOS': 173811, 'MOQUEGUA': 192740,
            'PASCO': 271904, 'PIURA': 2047954, 'PUNO': 1237997,
            'SAN MARTIN': 899648, 'TACNA': 370974, 'TUMBES': 251521,
            'UCAYALI': 589110
        }

        def normalize_text(text):
            """Normaliza texto"""
            if pd.isna(text):
                return text
            text = str(text).upper().strip()
            replacements = {'Á': 'A', 'É': 'E', 'Í': 'I', 'Ó': 'O', 'Ú': 'U'}
            for old, new in replacements.items():
                text = text.replace(old, new)
            return text

        # Filtrar y procesar datos por departamento
        for dept in departments_requested:
            dept_norm = normalize_text(dept)

            dept_data = df_github[df_github['departamento'].str.upper().str.strip() == dept_norm]

            for _, row in dept_data.iterrows():
                ubigeo_inei = str(int(row['inei'])) if pd.notna(row['inei']) else 'N/A'

                # Calcular población estimada del distrito
                superficie = row.get('superficie', None)
                densidad = row.get('pob_densidad_2020', None)

                poblacion_distrito = 'N/A'
                if pd.notna(superficie) and pd.notna(densidad):
                    try:
                        poblacion_distrito = int(float(superficie) * float(densidad))
                    except:
                        pass

                record = {
                    'Departamento': dept,
                    'Provincia': row.get('provincia', 'N/A'),
                    'Distrito': row.get('distrito', 'N/A'),
                    'UBIGEO': ubigeo_inei,
                    'Poblacion_Departamento': dept_poblacion.get(dept_norm, 'N/A'),
                    'Poblacion_Distrito_Estimada': poblacion_distrito,
                    'Densidad_Poblacional_2020': densidad if pd.notna(densidad) else 'N/A',
                    'Superficie_km2': superficie if pd.notna(superficie) else 'N/A',
                    'Altitud_msnm': row.get('altitude', 'N/A'),
                    'Latitud': row.get('latitude', 'N/A'),
                    'Longitud': row.get('longitude', 'N/A'),
                    'Porcentaje_Pobreza_Total': row.get('pct_pobreza_total', 'N/A'),
                    'Porcentaje_Pobreza_Extrema': row.get('pct_pobreza_extrema', 'N/A'),
                    'IDH_2019': row.get('idh_2019', 'N/A'),
                    'Capital': row.get('capital', 'N/A'),
                    'Region': row.get('region', 'N/A'),
                    'Macroregion_INEI': row.get('macroregion_inei', 'N/A')
                }

                result_data.append(record)

        # Crear DataFrame final
        df_final = pd.DataFrame(result_data)

        return df_final

    else:
        # Si no se pudieron descargar datos de GitHub, usar los existentes
        return df_existing

def create_summary_datasets(df_final):
    """Crea datasets de resumen"""

    print("\n" + "="*60)
    print("CREANDO DATASETS DE RESUMEN")
    print("="*60)

    # 1. Resumen por Departamento
    print("\n1. Resumen por Departamento...")

    dept_summary = []
    for dept in df_final['Departamento'].unique():
        dept_data = df_final[df_final['Departamento'] == dept]

        num_provincias = dept_data['Provincia'].nunique()
        num_distritos = len(dept_data)
        poblacion_dept = dept_data['Poblacion_Departamento'].iloc[0]

        # Sumar población estimada de distritos
        poblacion_distritos_total = 0
        for val in dept_data['Poblacion_Distrito_Estimada']:
            if val != 'N/A' and pd.notna(val):
                try:
                    poblacion_distritos_total += int(val)
                except:
                    pass

        dept_summary.append({
            'Departamento': dept,
            'Numero_Provincias': num_provincias,
            'Numero_Distritos': num_distritos,
            'Poblacion_Departamento_Oficial': poblacion_dept,
            'Poblacion_Distritos_Estimada_Total': poblacion_distritos_total if poblacion_distritos_total > 0 else 'N/A'
        })

    df_dept_summary = pd.DataFrame(dept_summary)

    # 2. Resumen por Provincia
    print("2. Resumen por Provincia...")

    prov_summary = []
    for dept in df_final['Departamento'].unique():
        dept_data = df_final[df_final['Departamento'] == dept]

        for prov in dept_data['Provincia'].unique():
            prov_data = dept_data[dept_data['Provincia'] == prov]

            num_distritos = len(prov_data)

            # Sumar población estimada
            poblacion_prov_est = 0
            for val in prov_data['Poblacion_Distrito_Estimada']:
                if val != 'N/A' and pd.notna(val):
                    try:
                        poblacion_prov_est += int(val)
                    except:
                        pass

            prov_summary.append({
                'Departamento': dept,
                'Provincia': prov,
                'Numero_Distritos': num_distritos,
                'Poblacion_Provincia_Estimada': poblacion_prov_est if poblacion_prov_est > 0 else 'N/A'
            })

    df_prov_summary = pd.DataFrame(prov_summary)

    return df_dept_summary, df_prov_summary

def main():
    """Función principal"""

    print("\n" + "="*60)
    print("SCRIPT FINAL - DATASET COMPLETO DE PERÚ")
    print("="*60)

    # Crear dataset final
    df_final = merge_and_create_final_dataset()

    if df_final is None:
        print("\n✗ No se pudo crear el dataset final")
        return

    # Crear resúmenes
    df_dept_summary, df_prov_summary = create_summary_datasets(df_final)

    # Guardar archivos
    print("\n" + "="*60)
    print("GUARDANDO ARCHIVOS FINALES")
    print("="*60)

    # 1. Dataset completo de distritos
    output_complete = 'peru_datos_completos.csv'
    df_final.to_csv(output_complete, index=False, encoding='utf-8-sig')
    print(f"\n✓ Dataset completo: {output_complete}")
    print(f"  - Registros: {len(df_final)}")
    print(f"  - Columnas: {len(df_final.columns)}")

    # 2. Resumen por departamento
    output_dept = 'peru_resumen_departamentos.csv'
    df_dept_summary.to_csv(output_dept, index=False, encoding='utf-8-sig')
    print(f"\n✓ Resumen departamentos: {output_dept}")
    print(f"  - Registros: {len(df_dept_summary)}")

    # 3. Resumen por provincia
    output_prov = 'peru_resumen_provincias.csv'
    df_prov_summary.to_csv(output_prov, index=False, encoding='utf-8-sig')
    print(f"\n✓ Resumen provincias: {output_prov}")
    print(f"  - Registros: {len(df_prov_summary)}")

    # Mostrar estadísticas
    print("\n" + "="*60)
    print("ESTADÍSTICAS FINALES")
    print("="*60)

    print(f"\nDepartamentos: {df_final['Departamento'].nunique()}")
    print(f"Provincias: {df_final['Provincia'].nunique()}")
    print(f"Distritos: {len(df_final)}")

    # Mostrar muestra de datos
    print("\n" + "="*60)
    print("MUESTRA DE DATOS (Primeros 5 registros)")
    print("="*60)
    print(df_final.head().to_string())

    # Mostrar resumen por departamento
    print("\n" + "="*60)
    print("RESUMEN POR DEPARTAMENTO")
    print("="*60)
    print(df_dept_summary.to_string(index=False))

    print(f"\n\n✓✓✓ PROCESO COMPLETADO EXITOSAMENTE ✓✓✓")
    print(f"\nArchivos generados:")
    print(f"  1. {output_complete} - Dataset completo con todos los distritos")
    print(f"  2. {output_dept} - Resumen por departamento")
    print(f"  3. {output_prov} - Resumen por provincia")

if __name__ == "__main__":
    main()
