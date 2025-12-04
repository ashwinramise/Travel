import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import Dash, dcc, html, Input, Output, State, callback, ALL, ctx
import dash_bootstrap_components as dbc
import json
import os

# Initialize the app
app = Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])

# Load data from CSV
# Get the current working directory
current_dir = os.getcwd()

# Build the path to the CSV file in the local directory
file_path = os.path.join(current_dir, "travel_destinations.csv")

# Read the CSV
df = pd.read_csv(file_path)

# Rename columns to match expected format
df.columns = ['No', 'Continent', 'Country', 'Entry_Condition', 'Best_Visa', 'Exp_Rating', 'Cost_Rating', 'Rating']

# Country name mapping for better choropleth matching
country_mapping = {
    'United Arab Emirates': 'United Arab Emirates',
    'Bosnia & Herzegovina': 'Bosnia and Herz.',
    'Dominican Republic': 'Dominican Rep.',
    'Trinidad and Tobago': 'Trinidad and Tobago',
    'Saint Kitts and Nevis': 'St. Kitts and Nevis',
    'Antigua & Barbuda': 'Antigua and Barb.',
    'Sao Tome & Principe': 'São Tomé and Principe',
    'St. Vincent & Grenadines': 'St. Vin. and Gren.',
    'North Macedonia': 'North Macedonia',
    'Turks & Caicos': 'Turks and Caicos Is.',
    'British Virgin Islands': 'British Virgin Is.',
    'Cape Verde': 'Cape Verde',
    'South Korea': 'South Korea',
    'Russia': 'Russia',
    'Timor-Leste': 'Timor-Leste'
}

df['Country_Mapped'] = df['Country'].replace(country_mapping)

# Initialize storage files if they don't exist
if not os.path.exists('favorites.json'):
    with open('favorites.json', 'w') as f:
        json.dump([], f)

if not os.path.exists('visited.json'):
    with open('visited.json', 'w') as f:
        json.dump([], f)

# Color scale
def get_color_scale():
    return [
        [0.0, 'rgb(165, 0, 38)'],    # Dark red (lowest)
        [0.2, 'rgb(215, 48, 39)'],   # Red
        [0.4, 'rgb(244, 109, 67)'],  # Orange-red
        [0.6, 'rgb(253, 174, 97)'],  # Orange
        [0.8, 'rgb(171, 217, 233)'], # Light blue-green
        [1.0, 'rgb(0, 104, 55)']     # Dark green (highest)
    ]

# Create choropleth map
def create_map(filtered_df):
    fig = px.choropleth(
        filtered_df,
        locations='Country_Mapped',
        locationmode='country names',
        color='Rating',
        hover_name='Country',
        hover_data={
            'Country_Mapped': False,
            'Rating': ':.1f',
            'Exp_Rating': True,
            'Cost_Rating': True,
            'Entry_Condition': True,
            'Best_Visa': True
        },
        color_continuous_scale=get_color_scale(),
        range_color=[4.5, 9.5],
        labels={
            'Rating': 'Combined Rating', 
            'Exp_Rating': 'Experience', 
            'Cost_Rating': 'Cost',
            'Entry_Condition': 'Entry',
            'Best_Visa': 'Best Visa'
        }
    )
    
    fig.update_layout(
        geo=dict(
            showframe=False,
            showcoastlines=True,
            projection_type='natural earth',
            bgcolor='rgba(240, 240, 240, 0.5)'
        ),
        height=600,
        margin=dict(l=0, r=0, t=40, b=0),
        coloraxis_colorbar=dict(
            title="Rating",
            tickvals=[4.5, 5.5, 6.5, 7.5, 8.5, 9.5],
            len=0.7
        )
    )
    
    return fig

# Helper functions for favorites and visited
def load_favorites():
    with open('favorites.json', 'r') as f:
        return json.load(f)

def save_favorites(favorites):
    with open('favorites.json', 'w') as f:
        json.dump(favorites, f)

def load_visited():
    with open('visited.json', 'r') as f:
        return json.load(f)

def save_visited(visited):
    with open('visited.json', 'w') as f:
        json.dump(visited, f)

# Create country card
def create_country_card(row, favorites, visited):
    country = row['Country']
    is_favorite = country in favorites
    is_visited = country in visited
    
    return dbc.Col([
        dbc.Card([
            dbc.CardBody([
                # Header with icons
                html.Div([
                    html.H5(country, className="mb-0", style={'display': 'inline-block'}),
                    html.Div([
                        html.Button(
                            "⭐" if is_favorite else "☆",
                            id={'type': 'favorite-btn', 'index': country},
                            n_clicks=0,
                            className="btn btn-sm btn-link",
                            style={'fontSize': '24px', 'padding': '0 5px', 'color': '#ffc107' if is_favorite else '#6c757d'}
                        ),
                        html.Button(
                            "✓" if is_visited else "○",
                            id={'type': 'visited-btn', 'index': country},
                            n_clicks=0,
                            className="btn btn-sm btn-link",
                            style={'fontSize': '24px', 'padding': '0 5px', 'color': '#28a745' if is_visited else '#6c757d'}
                        ),
                    ], style={'display': 'inline-block', 'float': 'right'})
                ], style={'marginBottom': '10px'}),
                
                html.H4(f"{row['Rating']}", className="text-success mb-2"),
                html.P(f"🎯 {row['Entry_Condition']}", className="text-muted small mb-1"),
                html.P(f"📋 Best Visa: {row['Best_Visa']}", className="small mb-1", style={'fontWeight': 'bold'}),
                html.P(f"Experience: {row['Exp_Rating']}/10", className="small mb-0"),
                html.P(f"Cost: {row['Cost_Rating']}/10", className="small mb-0"),
                html.P(f"📍 {row['Continent']}", className="small text-muted mt-2")
            ])
        ], className="mb-3 h-100")
    ], width=12, md=6, lg=4, xl=3)

# App Layout
app.layout = dbc.Container([
    # Hidden divs for storing state
    dcc.Store(id='favorites-store', data=load_favorites()),
    dcc.Store(id='visited-store', data=load_visited()),
    
    dbc.Row([
        dbc.Col([
            html.H1("🌍 Travel Destinations Dashboard", className="text-center mb-2"),
            html.P("100 Countries Ranked by Combined Rating", className="text-center text-muted mb-4")
        ])
    ]),
    
    # Stats Cards
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H6("Total Destinations", className="text-muted"),
                    html.H2(f"{len(df)}", className="text-primary")
                ])
            ])
        ], width=2),
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H6("Highest Rating", className="text-muted"),
                    html.H2(f"{df['Rating'].max()}", className="text-success")
                ])
            ])
        ], width=2),
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H6("Average Rating", className="text-muted"),
                    html.H2(f"{df['Rating'].mean():.2f}", className="text-warning")
                ])
            ])
        ], width=2),
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H6("Favorites", className="text-muted"),
                    html.H2(id="favorites-count", className="text-warning")
                ])
            ])
        ], width=2),
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H6("Visited", className="text-muted"),
                    html.H2(id="visited-count", className="text-success")
                ])
            ])
        ], width=2),
    ], className="mb-4"),
    
    # Tabs
    dbc.Tabs([
        dbc.Tab(label="📋 All Destinations", tab_id="list"),
        dbc.Tab(label="🗺️ Map View", tab_id="map"),
        dbc.Tab(label="⭐ Favorites", tab_id="favorites"),
        dbc.Tab(label="✓ Visited", tab_id="visited"),
    ], id="tabs", active_tab="list", className="mb-4"),
    
    html.Div(id="tab-content")
    
], fluid=True, className="p-4")

# Update counts
@app.callback(
    [Output('favorites-count', 'children'),
     Output('visited-count', 'children')],
    [Input('favorites-store', 'data'),
     Input('visited-store', 'data')]
)
def update_counts(favorites, visited):
    return len(favorites), len(visited)

# Callback for favorite button
@app.callback(
    Output('favorites-store', 'data'),
    Input({'type': 'favorite-btn', 'index': ALL}, 'n_clicks'),
    State('favorites-store', 'data'),
    prevent_initial_call=True
)
def toggle_favorite(n_clicks, favorites):
    if not ctx.triggered:
        return favorites
    
    button_id = ctx.triggered[0]['prop_id'].split('.')[0]
    country = json.loads(button_id)['index']
    
    if country in favorites:
        favorites.remove(country)
    else:
        favorites.append(country)
    
    save_favorites(favorites)
    return favorites

# Callback for visited button
@app.callback(
    Output('visited-store', 'data'),
    Input({'type': 'visited-btn', 'index': ALL}, 'n_clicks'),
    State('visited-store', 'data'),
    prevent_initial_call=True
)
def toggle_visited(n_clicks, visited):
    if not ctx.triggered:
        return visited
    
    button_id = ctx.triggered[0]['prop_id'].split('.')[0]
    country = json.loads(button_id)['index']
    
    if country in visited:
        visited.remove(country)
    else:
        visited.append(country)
    
    save_visited(visited)
    return visited

# Callback for tab content
@app.callback(
    Output("tab-content", "children"),
    [Input("tabs", "active_tab"),
     Input('favorites-store', 'data'),
     Input('visited-store', 'data')]
)
def render_tab_content(active_tab, favorites, visited):
    if active_tab == "map":
        return dbc.Container([
            dbc.Row([
                dbc.Col([
                    html.Label("Filter by Continent:", className="fw-bold"),
                    dcc.Dropdown(
                        id='continent-filter-map',
                        options=[{'label': 'All Continents', 'value': 'All'}] + 
                                [{'label': cont, 'value': cont} for cont in sorted(df['Continent'].unique())],
                        value='All',
                        clearable=False
                    )
                ], width=4)
            ], className="mb-3"),
            dbc.Row([
                dbc.Col([
                    dcc.Graph(id='world-map', config={'displayModeBar': True})
                ])
            ])
        ], fluid=True)
    
    elif active_tab == "favorites":
        favorite_countries = df[df['Country'].isin(favorites)]
        if len(favorite_countries) == 0:
            return html.Div([
                html.H3("No favorites yet!", className="text-center text-muted mt-5"),
                html.P("Click the ☆ icon on any country card to add it to your favorites.", 
                       className="text-center text-muted")
            ])
        
        return dbc.Container([
            dbc.Row([
                dbc.Col([
                    html.H3(f"⭐ Your Favorite Destinations ({len(favorite_countries)})", className="mb-3"),
                ])
            ]),
            dbc.Row([
                create_country_card(row, favorites, visited)
                for idx, row in favorite_countries.iterrows()
            ])
        ], fluid=True)
    
    elif active_tab == "visited":
        visited_countries = df[df['Country'].isin(visited)]
        if len(visited_countries) == 0:
            return html.Div([
                html.H3("No visited countries yet!", className="text-center text-muted mt-5"),
                html.P("Click the ○ icon on any country card to mark it as visited.", 
                       className="text-center text-muted")
            ])
        
        return dbc.Container([
            dbc.Row([
                dbc.Col([
                    html.H3(f"✓ Countries You've Visited ({len(visited_countries)})", className="mb-3"),
                ])
            ]),
            dbc.Row([
                create_country_card(row, favorites, visited)
                for idx, row in visited_countries.iterrows()
            ])
        ], fluid=True)
    
    else:
        # List View
        top_10 = df.nlargest(10, 'Rating')
        
        return dbc.Container([
            # Top 10 Destinations
            dbc.Row([
                dbc.Col([
                    html.H3("🏆 Top 10 Destinations", className="mb-3"),
                    dbc.Row([
                        create_country_card(row, favorites, visited)
                        for idx, row in top_10.iterrows()
                    ])
                ])
            ], className="mb-4"),
            
            # Filter Section
            dbc.Row([
                dbc.Col([
                    html.H3("Filter Destinations", className="mb-3"),
                    html.Label("Filter by Continent:", className="fw-bold"),
                    dcc.Dropdown(
                        id='continent-filter',
                        options=[{'label': 'All Continents', 'value': 'All'}] + 
                                [{'label': cont, 'value': cont} for cont in sorted(df['Continent'].unique())],
                        value='All',
                        clearable=False,
                        className="mb-3"
                    ),
                    html.Label("Filter by Minimum Rating:", className="fw-bold"),
                    dcc.Slider(
                        id='rating-slider',
                        min=4.5,
                        max=9.5,
                        step=0.5,
                        value=4.5,
                        marks={i: str(i) for i in range(5, 10)},
                        tooltip={"placement": "bottom", "always_visible": True}
                    )
                ], width=12)
            ], className="mb-4"),
            
            # Filtered Results
            dbc.Row([
                dbc.Col([
                    html.H3(id="results-header", className="mb-3"),
                    html.Div(id='filtered-results')
                ])
            ])
        ], fluid=True)

# Callback for filtered results in list view
@app.callback(
    [Output('filtered-results', 'children'),
     Output('results-header', 'children')],
    [Input('continent-filter', 'value'),
     Input('rating-slider', 'value'),
     Input('favorites-store', 'data'),
     Input('visited-store', 'data')]
)
def update_filtered_results(continent, min_rating, favorites, visited):
    filtered = df.copy()
    
    if continent != 'All':
        filtered = filtered[filtered['Continent'] == continent]
    
    filtered = filtered[filtered['Rating'] >= min_rating]
    filtered = filtered.sort_values('Rating', ascending=False)
    
    header = f"Showing {len(filtered)} Destinations"
    
    cards = dbc.Row([
        create_country_card(row, favorites, visited)
        for idx, row in filtered.iterrows()
    ])
    
    return cards, header

# Callback for map view
@app.callback(
    Output('world-map', 'figure'),
    Input('continent-filter-map', 'value')
)
def update_map(continent):
    filtered = df.copy()
    
    if continent != 'All':
        filtered = filtered[filtered['Continent'] == continent]
    
    return create_map(filtered)

if __name__ == '__main__':
    app.run(debug=True, port=8050)