import streamlit as st
import json
from datetime import datetime

st.set_page_config(page_title="Event Checkliste – Mercedes Walter Hasler AG", layout="wide")

DATA_FILE = "checklist_data.json"

# -------- Grundfunktionen --------
def load_data():
    try:
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return {"tasks": []}

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

def add_task(task, category, responsible, deadline):
    data = load_data()
    data["tasks"].append({
        "task": task,
        "category": category,
        "responsible": responsible,
        "deadline": str(deadline) if deadline else "",
        "done": False,
        "created": datetime.now().strftime("%Y-%m-%d")
    })
    save_data(data)

def update_task(index, done):
    data = load_data()
    data["tasks"][index]["done"] = done
    save_data(data)

# -------- Benutzeroberfläche --------
st.title("✅ Event Checkliste – Mercedes Walter Hasler AG")
st.caption("Planung · Teilnehmermanagement · EyeVIP · Logistik · Nachbereitung")

data = load_data()

# Fortschritt berechnen
total = len(data["tasks"])
done = sum(1 for t in data["tasks"] if t["done"])
progress = done / total if total else 0

# Fortschrittsanzeige
st.metric(label="Erledigt", value=f"{done} / {total} Aufgaben")
st.progress(progress)

categories = sorted(set(t["category"] for t in data["tasks"])) or [
    "Entscheidung", "Datum & Anfrage", "Organisation & Logistik",
    "Teilnehmermanagement", "EyeVIP", "Event-Tag", "Nachbereitung"
]

# -------- Aufgaben hinzufügen --------
with st.expander("➕ Neue Aufgabe hinzufügen"):
    task = st.text_input("Aufgabe")
    category = st.selectbox("Kategorie", categories)
    responsible = st.text_input("Verantwortlich")
    deadline = st.date_input("Deadline", datetime.today())
    add = st.button("Aufgabe hinzufügen")
    if add:
        if task.strip():
            add_task(task, category, responsible, deadline)
            st.success("Aufgabe hinzugefügt!")
            st.experimental_rerun()

# -------- Aufgabenübersicht --------
st.subheader("📋 Aufgabenübersicht")

selected_category = st.selectbox("Kategorie filtern", ["Alle"] + categories)

# Sortieren: offene zuerst
tasks_sorted = sorted(data["tasks"], key=lambda x: (x["done"], x["deadline"]))

for i, t in enumerate(tasks_sorted):
    if selected_category != "Alle" and t["category"] != selected_category:
        continue
    col1, col2, col3, col4, col5 = st.columns([0.05, 2.5, 1.2, 1, 1])
    with col1:
        done_state = st.checkbox("", t["done"], key=f"check_{i}")
        if done_state != t["done"]:
            update_task(i, done_state)
            st.experimental_rerun()
    with col2:
        txt = f"~~{t['task']}~~" if t["done"] else f"**{t['task']}**"
        st.markdown(txt)
    with col3:
        st.write(t.get("responsible", ""))
    with col4:
        st.write(t.get("deadline", ""))
    with col5:
        st.write(t.get("category", ""))

# -------- Footer --------
st.markdown("---")
st.caption("© Mercedes Walter Hasler AG · Interne Eventplanungstools · Erstellt in Streamlit")
