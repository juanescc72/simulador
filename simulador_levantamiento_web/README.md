# Simulador Inteligente de Levantamiento de Información

Aplicación web académica construida con Python y Streamlit.

## Requisitos
- Python 3.9 o superior

## Instalación
Abre una terminal en esta carpeta y ejecuta:

```bash
python -m venv venv
```

En Windows:
```bash
venv\Scripts\activate
```

En macOS/Linux:
```bash
source venv/bin/activate
```

Instala dependencias:
```bash
pip install -r requirements.txt
```

Inicia la aplicación:
```bash
streamlit run app.py
```

Se abrirá en el navegador (normalmente http://localhost:8501).

## Archivos admitidos
CSV, XLSX, XLS, JSON y TSV.

## Funcionalidades
- Carga de archivos estructurados.
- Vista previa y resumen ejecutivo de registros, variables, tipos, valores únicos y datos vacíos.
- Evaluación aleatoria con cinco modalidades: opción múltiple, respuesta única, emparejamiento, verdadero/falso y completar frase.
- Calificación y diagnóstico orientativo.

## Alcance y limitaciones
Esta primera versión genera preguntas automáticamente a partir de los encabezados y valores del archivo. No interpreta de forma semántica compleja el dominio ni descubre por sí sola reglas de negocio, actores o requerimientos. El resultado es un diagnóstico académico inicial que puede ampliarse con plantillas específicas o un modelo de lenguaje.
