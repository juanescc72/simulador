import random
import io
import json
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Simulador de Levantamiento de Información", page_icon="📊", layout="wide")

st.markdown("""
<style>
.main {background-color:#f7f8fb;}
h1, h2, h3 {color:#17324d;}
.stButton>button {background:#b51235;color:white;border:0;border-radius:8px;}
div[data-testid="stMetric"] {background:white;padding:14px;border-radius:10px;border:1px solid #e6e9ef;}
</style>
""", unsafe_allow_html=True)

st.title("📊 Simulador Inteligente de Levantamiento de Información")
st.caption("Universidad del Valle · Aplicación web académica")

if "df" not in st.session_state:
    st.session_state.df = None
if "questions" not in st.session_state:
    st.session_state.questions = []
if "submitted" not in st.session_state:
    st.session_state.submitted = False
if "answers" not in st.session_state:
    st.session_state.answers = {}

def load_data(uploaded):
    name = uploaded.name.lower()
    raw = uploaded.getvalue()
    if name.endswith(".csv"):
        try:
            return pd.read_csv(io.BytesIO(raw))
        except UnicodeDecodeError:
            return pd.read_csv(io.BytesIO(raw), encoding="latin-1")
    if name.endswith((".xlsx", ".xls")):
        return pd.read_excel(io.BytesIO(raw))
    if name.endswith(".json"):
        data = json.loads(raw.decode("utf-8"))
        return pd.json_normalize(data)
    if name.endswith(".tsv"):
        return pd.read_csv(io.BytesIO(raw), sep="\t")
    raise ValueError("Formato no compatible. Usa CSV, XLSX, XLS, JSON o TSV.")

def clean_df(df):
    df = df.copy()
    df.columns = [str(c).strip() for c in df.columns]
    df = df.dropna(how="all").dropna(axis=1, how="all")
    return df

def make_questions(df, count=10):
    cols = list(df.columns)
    questions = []
    if not cols:
        return questions
    rng = random.Random()
    usable = [c for c in cols if df[c].notna().any()]
    if not usable:
        return questions
    for i in range(count):
        kind = ["multiple", "short", "matching", "boolean", "fill"][i % 5]
        col = rng.choice(usable)
        series = df[col].dropna()
        vals = [str(x) for x in series.astype(str).unique() if str(x).strip()]
        sample = rng.choice(vals) if vals else ""
        if kind == "multiple":
            other_cols = [c for c in cols if c != col]
            options = [col] + rng.sample(other_cols, min(3, len(other_cols)))
            rng.shuffle(options)
            questions.append({"type":kind, "q":f"¿Cuál de las siguientes es una variable (columna) presente en el archivo?", "options":options, "answer":col, "skill":"Identificación de variables"})
        elif kind == "short":
            questions.append({"type":kind, "q":f"Escribe un valor que aparezca en la columna «{col}».", "answer":sample, "accepted":vals, "skill":"Reconocimiento de datos"})
        elif kind == "matching":
            other = rng.choice(usable)
            questions.append({"type":kind, "q":"Relaciona cada columna con un ejemplo de valor que contiene.", "pairs":[(col, sample), (other, str(df[other].dropna().iloc[0]) if df[other].notna().any() else "Sin dato")], "skill":"Relación entre atributos y datos"})
        elif kind == "boolean":
            questions.append({"type":kind, "q":f"En el archivo existe una columna llamada «{col}».", "answer":True, "skill":"Verificación de información"})
        else:
            questions.append({"type":kind, "q":f"Completa la frase: una de las columnas del archivo se llama «_____».", "answer":col, "skill":"Vocabulario y especificación"})
    rng.shuffle(questions)
    return questions

def show_analysis(df):
    st.subheader("Informe ejecutivo")
    c1,c2,c3=st.columns(3)
    c1.metric("Registros", f"{len(df):,}")
    c2.metric("Variables", len(df.columns))
    c3.metric("Celdas vacías", int(df.isna().sum().sum()))
    st.write("**Contexto temático detectado:** el sistema no asigna una temática fija; presenta un análisis estructural de los datos cargados.")
    st.write("**Variables identificadas:** " + ", ".join(map(str, df.columns)))
    st.markdown("**Resumen por variable**")
    summary=[]
    for col in df.columns:
        s=df[col]
        examples=[str(x) for x in s.dropna().astype(str).unique()[:4]]
        summary.append({"Variable":str(col),"Tipo detectado":str(s.dtype),"Datos no vacíos":int(s.notna().sum()),"Valores únicos":int(s.nunique(dropna=True)),"Ejemplos":", ".join(examples)})
    st.dataframe(pd.DataFrame(summary), use_container_width=True, hide_index=True)
    numeric=df.select_dtypes(include="number")
    if not numeric.empty:
        st.markdown("**Estadísticas de variables numéricas**")
        st.dataframe(numeric.describe().round(2), use_container_width=True)

uploaded=st.file_uploader("Carga un archivo de datos", type=["csv","xlsx","xls","json","tsv"], help="Admite Excel, CSV, JSON y TSV.")
if uploaded is not None:
    try:
        new_df=clean_df(load_data(uploaded))
        if new_df.empty or len(new_df.columns)==0:
            st.error("El archivo no contiene registros o columnas válidas.")
            st.session_state.df=None
        else:
            st.session_state.df=new_df
            st.session_state.source_name=uploaded.name
            st.session_state.questions=[]
            st.session_state.submitted=False
            st.success(f"Archivo «{uploaded.name}» cargado correctamente.")
    except Exception as e:
        st.error(f"No se pudo leer el archivo: {e}")

df=st.session_state.df
if df is not None:
    st.divider()
    st.subheader("Vista previa de los datos")
    st.dataframe(df.head(10), use_container_width=True)
    show_analysis(df)
    st.divider()
    st.subheader("Evaluación de levantamiento de información")
    count=st.slider("Cantidad de preguntas", min_value=5, max_value=20, value=10, step=5)
    if st.button("🎲 Generar evaluación", use_container_width=False):
        st.session_state.questions=make_questions(df, count)
        st.session_state.submitted=False
        st.session_state.answers={}
    if st.session_state.questions:
        st.info("La evaluación combina las cinco modalidades solicitadas. Las preguntas se construyen a partir de los encabezados y valores reales del archivo.")
        with st.form("quiz_form"):
            for idx,q in enumerate(st.session_state.questions):
                st.markdown(f"**Pregunta {idx+1}.** {q['q']}")
                if q["type"]=="multiple":
                    st.session_state.answers[idx]=st.radio("Selecciona una opción", q["options"], key=f"ans_{idx}", index=None)
                elif q["type"]=="short":
                    st.session_state.answers[idx]=st.text_input("Tu respuesta", key=f"ans_{idx}")
                elif q["type"]=="matching":
                    pairs=q["pairs"]
                    st.caption("Opciones de ejemplo: "+ " · ".join(v for _,v in pairs))
                    st.session_state.answers[idx]=st.selectbox(f"¿Qué valor corresponde a «{pairs[0][0]}»?", [v for _,v in pairs], key=f"ans_{idx}")
                elif q["type"]=="boolean":
                    st.session_state.answers[idx]=st.radio("Selecciona", ["Verdadero","Falso"], key=f"ans_{idx}", index=None)
                else:
                    st.session_state.answers[idx]=st.text_input("Completa la frase", key=f"ans_{idx}")
                st.caption("Modalidad: "+{"multiple":"Opción múltiple","short":"Respuesta única","matching":"Emparejamiento","boolean":"Falso o verdadero","fill":"Completar la frase"}[q["type"]])
                st.markdown("---")
            submitted=st.form_submit_button("Finalizar y calificar")
        if submitted:
            st.session_state.submitted=True
            score=0
            details=[]
            for idx,q in enumerate(st.session_state.questions):
                ans=st.session_state.answers.get(idx)
                if q["type"]=="multiple":
                    correct=ans==q["answer"]
                elif q["type"]=="short":
                    correct=str(ans or "").strip().casefold() in [x.casefold() for x in q["accepted"]]
                elif q["type"]=="matching":
                    correct=ans==q["pairs"][0][1]
                elif q["type"]=="boolean":
                    correct=(ans=="Verdadero")==q["answer"]
                else:
                    correct=str(ans or "").strip().casefold()==str(q["answer"]).casefold()
                score+=int(correct)
                details.append((idx+1,q,ans,correct))
            st.session_state.results={"score":score,"details":details}
    if st.session_state.submitted and "results" in st.session_state:
        result=st.session_state.results
        total=len(result["details"])
        pct=round(result["score"]/total*100) if total else 0
        st.subheader("Diagnóstico final")
        a,b=st.columns(2)
        a.metric("Puntaje",f"{result['score']} / {total}")
        b.metric("Desempeño",f"{pct}%")
        if pct>=80:
            level="Alto"
            feedback="Demuestras buen reconocimiento de variables y datos del archivo. Puedes fortalecer la formulación de preguntas a actores y la validación de reglas del dominio."
        elif pct>=60:
            level="Intermedio"
            feedback="Identificas varios elementos de la información, pero conviene reforzar la precisión al reconocer atributos y relacionarlos con sus valores."
        else:
            level="En desarrollo"
            feedback="Necesitas practicar la lectura de estructuras, la identificación de variables y la comprobación de información antes de formular requerimientos."
        st.markdown(f"### Nivel: {level}")
        st.write(feedback)
        st.markdown("**Revisión de respuestas**")
        for n,q,ans,ok in result["details"]:
            st.write(("✅" if ok else "❌")+f" Pregunta {n}: "+("Correcta" if ok else f"Respuesta esperada: {q['answer']}"))
        st.caption("Nota: este diagnóstico es orientativo. La generación automática usa patrones estructurales del archivo; no sustituye una entrevista real ni una validación experta de reglas de negocio.")
else:
    st.info("Para comenzar, carga un archivo Excel, CSV, JSON o TSV. El informe y la evaluación aparecerán aquí.")
