import streamlit as st
import pandas as pd
from datetime import date
from database import create_table, add_application, get_all_applications, update_status, delete_application, get_connection

st.set_page_config(page_title="Job Application Tracker", page_icon="💼", layout="wide")
st.title("Job Application Tracker & Analytics")
st.caption("Manage your career pipeline | Samvedita Soumya")
st.warning("Portfolio demo: hosted SQLite storage may reset and is shared by visitors. Do not enter confidential information.")
create_table()
statuses = ["Applied", "Interview", "Rejected", "Selected"]
with st.sidebar:
    st.header("Add application")
    with st.form("add", clear_on_submit=True):
        company = st.text_input("Company")
        role = st.text_input("Job role")
        location = st.text_input("Location")
        applied = st.date_input("Application date", date.today())
        status = st.selectbox("Status", statuses)
        salary = st.text_input("Expected salary (optional)")
        if st.form_submit_button("Add application"):
            try:
                add_application(company, role, location, applied.isoformat(), status, salary)
                st.success("Application added.")
            except ValueError as exc:
                st.error(str(exc))
columns = ["ID", "Company", "Role", "Location", "Date", "Status", "Salary"]
df = pd.DataFrame(get_all_applications(), columns=columns)
conn = get_connection()
try:
    history = dict(conn.execute("SELECT id, interviewed FROM job_applications").fetchall())
finally:
    conn.close()
a,b,c,d = st.columns(4)
a.metric("Applications", len(df))
b.metric("Interviews recorded", sum(history.values()))
c.metric("Selected", int((df["Status"] == "Selected").sum()))
d.metric("Interview rate", f"{100*sum(history.values())/len(df) if len(df) else 0:.1f}%")
st.subheader("Application pipeline")
if not df.empty:
    left,right = st.columns(2)
    left.bar_chart(df["Status"].value_counts().reindex(statuses, fill_value=0))
    right.bar_chart(df["Role"].value_counts().head(10))
query = st.text_input("Search company or role")
f1,f2 = st.columns(2)
selected = f1.multiselect("Filter status", statuses, default=statuses)
locations = sorted(df["Location"].fillna("").unique().tolist())
chosen = f2.multiselect("Filter location", locations, default=locations)
filtered = df[df["Status"].isin(selected) & df["Location"].fillna("").isin(chosen)]
if query:
    filtered = filtered[filtered["Company"].str.contains(query, case=False, regex=False) | filtered["Role"].str.contains(query, case=False, regex=False)]
st.dataframe(filtered, hide_index=True, use_container_width=True)
def safe_csv(frame):
    result = frame.copy()
    for col in result.select_dtypes(include="object"):
        result[col] = result[col].map(lambda x: "'" + x if isinstance(x,str) and x.lstrip().startswith(("=", "+", "-", "@")) else x)
    return result.to_csv(index=False).encode("utf-8")
st.download_button("Export filtered CSV", safe_csv(filtered), "applications.csv", "text/csv")
if not df.empty:
    st.subheader("Manage application")
    labels = {row.ID: f"{row.Company} — {row.Role} (#{row.ID})" for row in df.itertuples()}
    app_id = st.selectbox("Application", list(labels), format_func=labels.get)
    current = df.loc[df["ID"] == app_id, "Status"].iloc[0]
    new_status = st.selectbox("New status", statuses, index=statuses.index(current) if current in statuses else 0)
    if st.button("Update status"):
        update_status(int(app_id), new_status)
        st.rerun()
    confirm = st.checkbox("Confirm permanent deletion")
    if st.button("Delete application", disabled=not confirm):
        delete_application(int(app_id))
        st.rerun()
else:
    st.info("Add your first application using the sidebar.")
