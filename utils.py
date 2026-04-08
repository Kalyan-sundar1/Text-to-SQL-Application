import plotly.express as px

def detect_chart_type(query):
    query = query.lower()

    if "trend" in query or "over time" in query:
        return "line"
    elif "distribution" in query or "percentage" in query:
        return "pie"
    else:
        return "bar"


def plot_chart(df, chart_type):
    if df.shape[1] < 2:
        return None

    x = df.columns[0]
    y = df.columns[1]

    if chart_type == "bar":
        return px.bar(df, x=x, y=y)
    elif chart_type == "line":
        return px.line(df, x=x, y=y)
    elif chart_type == "pie":
        return px.pie(df, names=x, values=y)