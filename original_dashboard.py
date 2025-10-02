import pandas as pd
import dash
from dash import dcc, html, Input, Output
import plotly.express as px

# -------------------------
# Load & preprocess data
# -------------------------
data = pd.read_csv(r"/workspaces/Global-Economic-Indicators/Filtered_data.csv")
data.columns = data.columns.str.strip().str.replace('\xa0', ' ', regex=False)

# Convert columns
data['year'] = pd.to_numeric(data['year'], errors='coerce').dropna().astype(int)
for col in ['GDP', 'Inflation Rate', 'Unemployment', 'Interest Rate', 'Govt. Debts']:
    data[col] = pd.to_numeric(data[col].astype(str).str.replace(',', '', regex=False).str.strip(), errors='coerce')

data = data.sort_values(by=['country_name', 'year'])
data['GDP_growth_pct'] = data.groupby('country_name')['GDP'].pct_change() * 100

# -------------------------
# Dash App
# -------------------------
app = dash.Dash(__name__)
app.title = "G7 Economic Indicators"

countries_sorted = sorted(data['country_name'].unique())
years_sorted = sorted(data['year'].unique())

# -------------------------
# Layout
# -------------------------
app.layout = html.Div(
    style={
        'minHeight': '100vh',
        'background': 'linear-gradient(to bottom, #001a0f, #004d26)',
        'padding': '20px',
        'fontFamily': '"Segoe UI", "Roboto", "Helvetica Neue", sans-serif',
        'color': 'white',
        'display': 'flex',
        'flexDirection': 'column'
    },
    children=[

        # Header
        html.Div([
            html.H1("G7 Economic Indicators Dashboard",
                    style={'textAlign': 'center', 'fontWeight': '700', 'fontSize': '36px'}),
            html.Hr(style={'borderColor': '#006644', 'margin': '10px 0'}),
            html.P("A dashboard to explore the economic health using key macroeconomic indicators of G7 countries (2010–2025).",
                   style={'textAlign': 'center', 'color': '#b3ccb3', 'fontSize': '18px', 'margin': '5px'}),
            html.P("Track GDP, inflation, unemployment, interest rates, and government debts with interactive filters.",
                   style={'textAlign': 'center', 'color': '#99cc99', 'fontSize': '16px', 'margin': '0'})
        ], style={'marginBottom': '30px'}),

        # Main body
        html.Div([
            # Left: KPIs + Graphs
            html.Div([
                # KPI row 1
                html.Div([
                    html.Div([html.H3("GDP"), html.P(id="gdp-value", className="kpi-value")], className="kpi-card"),
                    html.Div([html.H3("GDP Growth"), html.P(id="gdp-growth-value", className="kpi-value")], className="kpi-card"),
                    html.Div([html.H3("Inflation"), html.P(id="inflation-value", className="kpi-value")], className="kpi-card"),
                ], style={'display': 'flex', 'gap': '20px', 'marginBottom': '20px'}),

                # KPI row 2
                html.Div([
                    html.Div([html.H3("Unemployment"), html.P(id="unemp-value", className="kpi-value")], className="kpi-card"),
                    html.Div([html.H3("Interest Rate"), html.P(id="interest-value", className="kpi-value")], className="kpi-card"),
                ], style={'display': 'flex', 'gap': '20px'}),

                # GDP Growth Chart (full width)
                html.Div([
                    html.H3("GDP Growth Trend by Year", style={'color': '#99ffcc', 'textAlign': 'center'}),
                    dcc.Graph(id="gdp-growth-trend", style={'height': '300px'})
                ], className="chart-card", style={'marginTop': '30px'}),

                # Row with half-width charts
                html.Div([
                    # Left: Inflation + Unemployment (50%)
                    html.Div([
                        html.H3("Sum of Inflation & Unemployment by Year", style={'color': '#99ffcc', 'textAlign': 'center'}),
                        dcc.Graph(id="infl-unemp-trend", style={'height': '250px'})
                    ], className="chart-card", style={'flex': '1', 'marginRight': '10px'}),

                    # Right: placeholder (future use)
                    html.Div([
                        html.H3("Reserved for Next Visualization", style={'color': '#cccccc', 'textAlign': 'center'})
                    ], className="chart-card", style={'flex': '1', 'marginLeft': '10px'})
                ], style={'display': 'flex', 'marginTop': '20px'})
            ], style={'flex': '3'}),

            # Right: Filters + Summary
            html.Div([
                html.H4("Select Countries", style={'marginBottom': '10px'}),
                dcc.Checklist(
                    id="country-filter",
                    options=[{'label': c, 'value': c} for c in countries_sorted],
                    value=countries_sorted.copy(),
                    inline=False,
                    style={'color': 'white', 'fontSize': '14px'}
                ),

                html.Hr(style={'borderColor': '#004d26', 'marginTop': '12px', 'marginBottom': '12px'}),

                html.H4("Select Years", style={'marginBottom': '10px'}),
                dcc.Checklist(
                    id="year-filter",
                    options=[{'label': str(y), 'value': y} for y in years_sorted],
                    value=years_sorted.copy(),
                    inline=False,
                    style={'color': 'white', 'fontSize': '14px'}
                ),

                html.Div([
                    html.H4("Summary", style={'color': '#99ffcc', 'marginBottom': '8px'}),
                    html.P(id="summary-text", style={'fontSize': '14px', 'lineHeight': '1.6', 'whiteSpace': 'pre-line'})
                ], className="chart-card", style={'marginTop': '18px'})
            ], style={
                'flex': '1',
                'backgroundColor': '#002b1a',
                'padding': '15px',
                'borderRadius': '10px',
                'maxHeight': '600px',
                'overflowY': 'auto',
                'marginLeft': '20px'
            })
        ], style={'display': 'flex'})
    ]
)

# -------------------------
# Callbacks
# -------------------------
@app.callback(
    Output("gdp-value", "children"),
    Output("gdp-growth-value", "children"),
    Output("inflation-value", "children"),
    Output("unemp-value", "children"),
    Output("interest-value", "children"),
    Output("summary-text", "children"),
    Input("country-filter", "value"),
    Input("year-filter", "value")
)
def update_kpis(selected_countries, selected_years):
    dff = data.copy()
    if selected_countries:
        dff = dff[dff['country_name'].isin(selected_countries)]
    if selected_years:
        dff = dff[dff['year'].isin(selected_years)]
    if dff.empty:
        return "N/A", "N/A", "N/A", "N/A", "N/A", "No data available."

    gdp_val = f"${dff['GDP'].mean():,.0f}"
    gdp_growth_val = f"{dff['GDP_growth_pct'].mean():.2f}%" if dff['GDP_growth_pct'].notna().any() else "N/A"
    inflation_val = f"{dff['Inflation Rate'].mean():.2f}%"
    unemp_val = f"{dff['Unemployment'].mean():.2f}%"
    interest_val = f"{dff['Interest Rate'].mean():.2f}%"

    summary = f"""
Selection: {', '.join(selected_countries) if selected_countries else 'All countries'}
Years: {', '.join([str(y) for y in selected_years]) if selected_years else 'All years'}

Average GDP: {gdp_val}
Average GDP Growth: {gdp_growth_val}
Average Inflation: {inflation_val}
Average Unemployment: {unemp_val}
Average Interest Rate: {interest_val}
"""
    return gdp_val, gdp_growth_val, inflation_val, unemp_val, interest_val, summary


@app.callback(
    Output("gdp-growth-trend", "figure"),
    Input("country-filter", "value"),
    Input("year-filter", "value")
)
def update_gdp_growth_trend(selected_countries, selected_years):
    dff = data.copy()
    if selected_countries:
        dff = dff[dff['country_name'].isin(selected_countries)]
    if selected_years:
        dff = dff[dff['year'].isin(selected_years)]
    if dff.empty:
        return px.line(title="No data")
    fig = px.line(dff, x="year", y="GDP_growth_pct", color="country_name",
                  markers=True, labels={'GDP_growth_pct': 'GDP Growth (%)'})
    fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                      font=dict(color="white"), title_x=0.5,
                      margin=dict(l=20, r=20, t=40, b=20))
    return fig


@app.callback(
    Output("infl-unemp-trend", "figure"),
    Input("country-filter", "value"),
    Input("year-filter", "value")
)
def update_infl_unemp(selected_countries, selected_years):
    dff = data.copy()
    if selected_countries:
        dff = dff[dff['country_name'].isin(selected_countries)]
    if selected_years:
        dff = dff[dff['year'].isin(selected_years)]
    if dff.empty:
        return px.line(title="No data")

    agg = dff.groupby("year")[["Unemployment", "Inflation Rate"]].sum().reset_index()

    fig = px.line(agg, x="year", y=["Unemployment", "Inflation Rate"],
                  markers=True, labels={'value': 'Sum (%)', 'variable': 'Indicator'},
                  title="Sum of Inflation & Unemployment by Year")
    fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                      font=dict(color="white"), title_x=0.5,
                      margin=dict(l=20, r=20, t=40, b=20))
    return fig


# -------------------------
# Styling
# -------------------------
app.index_string = '''
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>G7 Dashboard</title>
        {%favicon%}
        {%css%}
        <style>
            .kpi-card {
                background-color: #00331f;
                padding: 20px;
                border-radius: 12px;
                text-align: center;
                flex: 1;
                box-shadow: 0 4px 10px rgba(0,0,0,0.3);
            }
            .kpi-card h3 {
                margin: 0;
                font-size: 18px;
                color: #99ffcc;
            }
            .kpi-value {
                margin-top: 10px;
                font-size: 22px;
                font-weight: bold;
                color: #ffffff;
            }
            .chart-card {
                background-color: #00331f;
                padding: 20px;
                border-radius: 12px;
                box-shadow: 0 4px 10px rgba(0,0,0,0.3);
            }
        </style>
    </head>
    <body>
        {%app_entry%}
        <footer>
            {%config%}
            {%scripts%}
            {%renderer%}
        </footer>
    </body>
</html>
'''

if __name__ == '__main__':
    app.run(debug=True)
