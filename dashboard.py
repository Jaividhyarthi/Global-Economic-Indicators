import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import dash
from dash import dcc, html

# Load data
data = pd.read_csv(r"/workspaces/Global-Economic-Indicators/Filtered_data.csv")

# KPI calculations
total_gdp = data['GDP'].sum()
avg_inflation = data['Inflation Rate'].mean()
avg_unemployment = data['Unemployment'].mean()
avg_interest = data['Interest Rate'].mean()
avg_govt_debts = data['Govt. Debts'].mean()

# GDP Trend Line Chart
fig_gdp_trend = px.line(
    data, x='year', y='GDP', color='country_name',
    title='GDP Trend (2010-2025) by Country'
)

# Unemployment and Inflation Line Chart
fig_unemp_inflation = go.Figure()
for country in data['country_name'].unique():
    country_data = data[data['country_name'] == country]
    fig_unemp_inflation.add_trace(go.Scatter(
        x=country_data['year'], y=country_data['Unemployment'],
        mode='lines', name=f'Unemployment - {country}'
    ))
    fig_unemp_inflation.add_trace(go.Scatter(
        x=country_data['year'], y=country_data['Inflation Rate'],
        mode='lines', name=f'Inflation - {country}'
    ))
fig_unemp_inflation.update_layout(title='Unemployment and Inflation Rates by Country')

# Choropleth Map (ensure you have country ISO codes)
# You can create a mapping if your CSV only has country names
country_iso = {
    'United States': 'USA',
    'Canada': 'CAN',
    'United Kingdom': 'GBR',
    'Germany': 'DEU',
    'Italy': 'ITA',
    'Japan': 'JPN'
}
data['iso_alpha'] = data['country_name'].map(country_iso)

fig_map = px.choropleth(
    data, locations="iso_alpha", color="GDP",
    hover_name="country_name", title="GDP by Country (2010-2025)",
    color_continuous_scale=px.colors.sequential.Plasma
)

# Dash App
app = dash.Dash(__name__)

app.layout = html.Div([
    html.H1("G7 Economic Indicators Dashboard", style={'textAlign': 'center'}),

    html.Div([
        html.Div([html.H3("Total GDP"), html.P(f"${total_gdp:,.0f}")], className='kpi'),
        html.Div([html.H3("Avg Inflation Rate"), html.P(f"{avg_inflation:.2f}%")], className='kpi'),
        html.Div([html.H3("Avg Unemployment"), html.P(f"{avg_unemployment:.2f}%")], className='kpi'),
        html.Div([html.H3("Avg Interest Rate"), html.P(f"{avg_interest:.2f}%")], className='kpi'),
        html.Div([html.H3("Avg Govt. Debts"), html.P(f"{avg_govt_debts:.2f}%")], className='kpi')
    ], style={'display': 'flex', 'justify-content': 'space-around', 'margin': '20px 0'}),

    dcc.Graph(figure=fig_gdp_trend),
    dcc.Graph(figure=fig_unemp_inflation),
    dcc.Graph(figure=fig_map)
])

if __name__ == '__main__':
    app.run(debug=True)
