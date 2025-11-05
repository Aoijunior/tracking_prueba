# Datos Geográficos y Demográficos de Perú

Dataset completo de los 25 departamentos de Perú, con información detallada de provincias, distritos y datos demográficos.

## 📊 Archivos Generados

### 1. `peru_datos_completos.csv` (Principal)
Dataset completo con **1,893 distritos** de los 25 departamentos de Perú.

**Columnas incluidas:**
- `Departamento`: Nombre del departamento
- `Provincia`: Nombre de la provincia
- `Distrito`: Nombre del distrito
- `UBIGEO`: Código geográfico oficial INEI
- `Poblacion_Departamento`: Población oficial por departamento (INEI 2024)
- `Poblacion_Distrito_Estimada`: Población estimada del distrito (calculada: densidad × superficie)
- `Densidad_Poblacional_2020`: Habitantes por km² (datos 2020)
- `Superficie_km2`: Área del distrito en kilómetros cuadrados
- `Altitud_msnm`: Altitud sobre el nivel del mar en metros
- `Latitud`: Coordenada latitud
- `Longitud`: Coordenada longitud
- `Porcentaje_Pobreza_Total`: % de población en situación de pobreza
- `Porcentaje_Pobreza_Extrema`: % de población en pobreza extrema
- `IDH_2019`: Índice de Desarrollo Humano 2019
- `Capital`: Capital del distrito
- `Region`: Región geográfica
- `Macroregion_INEI`: Macro-región según clasificación INEI

### 2. `peru_resumen_departamentos.csv`
Resumen agregado de los **25 departamentos** con estadísticas generales.

**Columnas incluidas:**
- `Departamento`: Nombre del departamento
- `Numero_Provincias`: Cantidad de provincias en el departamento
- `Numero_Distritos`: Cantidad de distritos en el departamento
- `Poblacion_Departamento_Oficial`: Población oficial (INEI 2024)
- `Poblacion_Distritos_Estimada_Total`: Suma de población estimada de todos los distritos

### 3. `peru_resumen_provincias.csv`
Resumen de las **196 provincias** de Perú.

**Columnas incluidas:**
- `Departamento`: Departamento al que pertenece
- `Provincia`: Nombre de la provincia
- `Numero_Distritos`: Cantidad de distritos en la provincia
- `Poblacion_Provincia_Estimada`: Población estimada de la provincia

## 🌎 Departamentos Incluidos

Los 25 departamentos de Perú:

1. AMAZONAS (84 distritos, 7 provincias)
2. ANCASH (166 distritos, 20 provincias)
3. APURIMAC (85 distritos, 7 provincias)
4. AREQUIPA (109 distritos, 8 provincias)
5. AYACUCHO (124 distritos, 11 provincias)
6. CAJAMARCA (127 distritos, 13 provincias)
7. CALLAO (7 distritos, 1 provincia)
8. CUSCO (116 distritos, 13 provincias)
9. HUANCAVELICA (102 distritos, 7 provincias)
10. HUANUCO (84 distritos, 11 provincias)
11. ICA (43 distritos, 5 provincias)
12. JUNIN (124 distritos, 9 provincias)
13. LA LIBERTAD (83 distritos, 12 provincias)
14. LAMBAYEQUE (38 distritos, 3 provincias)
15. LIMA (172 distritos, 10 provincias)
16. LORETO (55 distritos, 8 provincias)
17. MADRE DE DIOS (11 distritos, 3 provincias)
18. MOQUEGUA (21 distritos, 3 provincias)
19. PASCO (29 distritos, 3 provincias)
20. PIURA (65 distritos, 8 provincias)
21. PUNO (110 distritos, 13 provincias)
22. SAN MARTIN (78 distritos, 10 provincias)
23. TACNA (28 distritos, 4 provincias)
24. TUMBES (13 distritos, 3 provincias)
25. UCAYALI (19 distritos, 4 provincias)

## 📈 Estadísticas Generales

- **Total Departamentos**: 25
- **Total Provincias**: 196
- **Total Distritos**: 1,893
- **Población Total de Perú**: ~34 millones (2024)

## 🔍 Fuentes de Datos

### Fuentes Principales

1. **INEI (Instituto Nacional de Estadística e Informática)**
   - Fuente oficial de datos estadísticos de Perú
   - Datos de población departamental 2024
   - https://www.inei.gob.pe/

2. **GitHub: jmcastagnetto/ubigeo-peru-aumentado**
   - Datos UBIGEO con equivalencias entre códigos RENIEC e INEI
   - Información geográfica: coordenadas, altitud, superficie
   - Datos demográficos: densidad poblacional, pobreza, IDH
   - https://github.com/jmcastagnetto/ubigeo-peru-aumentado

### Cálculos y Estimaciones

- **Población por Distrito**: Estimada mediante la fórmula:
  ```
  Población = Densidad Poblacional (hab/km²) × Superficie (km²)
  ```
  Basada en datos de densidad poblacional 2020

## 📝 Notas Importantes

1. **Datos de Población Departamental**: Son datos oficiales del INEI (proyecciones 2024)

2. **Población por Distrito**: Son **estimaciones** calculadas a partir de:
   - Densidad poblacional 2020
   - Superficie del distrito
   - Estas estimaciones pueden variar de los datos censales oficiales

3. **UBIGEO**: Código geográfico oficial usado en Perú para identificar ubicaciones administrativas (departamento-provincia-distrito)

4. **Encoding**: Los archivos CSV están codificados en UTF-8 con BOM para correcta visualización de tildes y eñes

## 🛠️ Scripts Incluidos

### `scrape_peru_data_v2.py`
Script principal que descarga y procesa datos UBIGEO desde GitHub.

**Uso:**
```bash
python3 scrape_peru_data_v2.py
```

### `create_final_dataset.py`
Script que crea el dataset final con todas las estadísticas y cálculos.

**Uso:**
```bash
python3 create_final_dataset.py
```

### Dependencias
```bash
pip install -r requirements.txt
```

Paquetes requeridos:
- requests
- pandas
- openpyxl
- xlrd

## 📊 Ejemplos de Uso

### Leer el dataset completo en Python

```python
import pandas as pd

# Cargar datos completos
df = pd.read_csv('peru_datos_completos.csv', encoding='utf-8-sig')

# Ver primeros registros
print(df.head())

# Filtrar por departamento
lima = df[df['Departamento'] == 'LIMA']
print(f"Lima tiene {len(lima)} distritos")

# Distritos más poblados
top_10 = df.nlargest(10, 'Poblacion_Distrito_Estimada')
print(top_10[['Departamento', 'Distrito', 'Poblacion_Distrito_Estimada']])
```

### Análisis por región

```python
# Resumen por departamento
resumen = pd.read_csv('peru_resumen_departamentos.csv', encoding='utf-8-sig')

# Departamentos más poblados
top_dept = resumen.nlargest(5, 'Poblacion_Departamento_Oficial')
print(top_dept)

# Total de distritos por departamento
print(resumen[['Departamento', 'Numero_Distritos']].sort_values('Numero_Distritos', ascending=False))
```

## 📜 Licencia

Los datos provienen de fuentes públicas del gobierno peruano (INEI) y repositorios de código abierto.

## 🤝 Contribuciones

Para mejoras o correcciones en los datos, por favor:
1. Verifica con fuentes oficiales (INEI)
2. Documenta los cambios propuestos
3. Indica la fuente de los datos actualizados

## 📅 Última Actualización

- **Fecha**: Noviembre 2025
- **Población Departamental**: Proyecciones INEI 2024
- **Datos Geográficos**: Actualizados según UBIGEO oficial
- **Densidad Poblacional**: Datos 2020

## ⚠️ Disclaimer

Los datos de población por distrito son **estimaciones** basadas en cálculos matemáticos. Para datos oficiales exactos, consultar directamente al INEI:
- https://www.inei.gob.pe/
- https://censo2017.inei.gob.pe/

---

**Elaborado con datos de:**
- INEI (Instituto Nacional de Estadística e Informática de Perú)
- jmcastagnetto/ubigeo-peru-aumentado (GitHub)
