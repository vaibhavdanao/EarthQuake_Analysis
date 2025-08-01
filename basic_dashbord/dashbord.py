import dash
from dash import dcc, html
import pandas as pd
import plotly.express as px
from dash.dependencies import Input, Output

# Load CSV file
df = pd.read_csv("./earthquakeanalysis/silver/20250506/monthlycsv/monthly.csv")

# Convert timestamp (ms) to datetime
df['event_time'] = pd.to_datetime(df['timestamp'], unit='ms')

# Initialize Dash app
app = dash.Dash(__name__)

# Layout
app.layout = html.Div([
    html.H1("Earthquake Monitoring Dashboard", style={'textAlign': 'center'}),

    dcc.DatePickerRange(
        id='date-range',
        start_date=df['event_time'].min().strftime('%Y-%m-%d'),  # Ensure correct format
        end_date=df['event_time'].max().strftime('%Y-%m-%d'),
        display_format='YYYY-MM-DD',
    ),

    dcc.Graph(id='map-plot'),
    dcc.Graph(id='time-series-plot')
])

# Callback to update figures
@app.callback(
    [Output('map-plot', 'figure'),
     Output('time-series-plot', 'figure')],
    [Input('date-range', 'start_date'),
     Input('date-range', 'end_date')]
)
def update_graphs(start_date, end_date):
    # Convert string dates to datetime objects
    start_date = pd.to_datetime(start_date)
    end_date = pd.to_datetime(end_date)

    # Filter by selected date range
    filtered_df = df[(df['event_time'] >= start_date) & (df['event_time'] <= end_date)]

    # Ensure that magnitude values are non-negative for size (e.g., set negative values to 0.1)
    filtered_df['size'] = filtered_df['magnitude'].apply(lambda x: max(x, 0.1))  # Adjust negative values to a minimum size

    # Map Plot
    map_fig = px.scatter_mapbox(
        filtered_df,
        lat='latitude',
        lon='longitude',
        color='magnitude',
        size='size',  # Use the adjusted size column
        hover_name='location',
        hover_data={'depth': True, 'event_time': True},
        color_continuous_scale=px.colors.sequential.Inferno[::-1],
        zoom=1,
        height=800
    )
    map_fig.update_layout(mapbox_style="open-street-map", title="Earthquake Locations")

    # Time Series Plot
    time_fig = px.line(
        filtered_df.sort_values('event_time'),
        x='event_time',
        y='magnitude',
        title='Earthquake Magnitudes Over Time'
    )

    return map_fig, time_fig

if __name__ == '__main__':
    app.run(debug=True)
