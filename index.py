from dash import dcc, Input, Output, Dash, clientside_callback, State, html
import dash_mantine_components as dmc
import plotly.express as px
import pandas as pd
from dash_iconify import DashIconify


app = Dash()

data = pd.read_csv("assets/2019.csv")


def options():

    return [{"value": "Score", "label": "Happiness Score"},
            {"value": "GDP per capita", "label": "GDP per capita"},
            {"value": "Social support", "label": "Social support"},
            {"value": "Healthy life expectancy",
                "label": "Healthy life expectancy"},
            {"value": "Freedom to make life choices",
                "label": "Freedom to make life choices"},
            {"value": "Generosity", "label": "Generosity"},
            {"value": "Perceptions of corruption", "label": "Perceptions of corruption"}]


# layout part
app.layout = dmc.MantineProvider(

    theme='black',
    children=[
        dmc.Flex([
            dmc.Flex(
                dmc.Title("World Happiness Index Dashboard", order=1),
                align='center', justify='center'),

            dmc.Flex([
                dmc.Select(
                    label="Select your metric",
                    placeholder="Select one",
                    id="metric-dropdown",
                    value="Score",
                    data=options(),
                    w=200,
                    mb=10,
                )

            ], align='flex-start', justify="flex-start", className="test"),

            dmc.Flex(
                dcc.Graph(id="world-map"),
                w="90%", justify="center", align="center"),

            dmc.Flex([
                dmc.Flex(id='data-insights'),
                dmc.Flex(id='top-bottom-countries', direction="column"),
            ], direction="column", gap=20),

            dmc.Flex([
                dmc.Flex(id="country-details", flex=1),
            ])

        ], direction='column', mt=20, pr=50, pl=50, justify='center', align='center', gap=30)
    ]
)

# callbacks part
# World Map CallBack -> DropDown Input -> Show Maps Results


@app.callback(
    Output("world-map", "figure"),
    Input("metric-dropdown", "value")
)
def world_map(select_metric):

    # represents the map
    fig = px.choropleth(
        data,
        locations='Country or region',
        locationmode='country names',
        color=select_metric,
        hover_name='Country or region',
        color_continuous_scale=px.colors.sequential.Aggrnyl_r,
        title=f"World Happiness Index: {select_metric}"
    )

    fig.update_layout(margin={'r': 0, 't': 30, 'l': 0, 'b': 20})

    return fig


# Top and Bottom country for each Data Input
@app.callback(
    Output("data-insights", "children"),
    Input("metric-dropdown", "value")
)
def insights(selected_metric):

    # here we gonna take the name of indice selected it is the highest and the lowest
    highest = data.loc[data[selected_metric].idxmax()]
    print(highest)

    lowest = data.loc[data[selected_metric].idxmin()]
    print(lowest)

    # showing the name of country and the selected metric, to better view
    insights = [
        dmc.Title(
            f'Highest: {selected_metric}: {highest['Country or region']} ({highest[selected_metric]})', order=3),
        dmc.Divider(variant='solid'),
        dmc.Title(
            f'Lowest: {selected_metric}: {lowest['Country or region']} ({lowest[selected_metric]})', order=3)
    ]

    return insights

# display top and bottom 5


@app.callback(
    Output("top-bottom-countries", "children"),
    Input("metric-dropdown", "value")
)
def top_5_and_bottom_5(selected_metric):
    #   parametros:    numero de linhas pra retorna, nome da coluna
    top_countries = data.nlargest(5, selected_metric)
    bottom_countries = data.nsmallest(5, selected_metric)

    top_countries_list = dmc.List([dmc.ListItem(
        f"{row['Country or region']}: {row[selected_metric]}")for _, row in top_countries.iterrows()])

    bottom_countries_list = dmc.List([dmc.ListItem(
        f"{row['Country or region']}: {row[selected_metric]}")for _, row in bottom_countries.iterrows()], className='reverse')

    return dmc.Flex([

        dmc.Flex([
            dmc.Title('Top 5', order=4),
            top_countries_list
        ], flex=1, direction="column"),
        dmc.Flex([
            dmc.Title('Bottom 5', order=4),
            bottom_countries_list
        ], flex=1, direction="column")

    ], className='top-bottom-block')

# click and display about the country


@app.callback(
    Output("country-details", "children"),
    Input("world-map", "clickData")
)
def click_display_country(clickData):

    if clickData:
        country_name = clickData['points'][0]['location']
        country_data = data[data['Country or region'] == country_name]

        if not country_data.empty:
            # the row of country selected
            country = country_data.iloc[0]
            print(country)

            details = [

                dmc.Title("Details for " + country_name, order=3),
                dmc.Text(f"Overall Rank:{country['Overall rank']}", size='md'),
                dmc.Text(f"Score:{country['Score']}", size='md'),
                dmc.Text(
                    f"GDP per capita:{country['GDP per capita']}", size='md'),
                dmc.Text(
                    f"Social Support:{country['Social support']}", size='md'),
                dmc.Text(
                    f"Freedom to make life choices:{country['Freedom to make life choices']}", size='md'),
                dmc.Text(f"Generosity:{country['Generosity']}", size='md'),
                dmc.Text(
                    f"Perceptions of corruption:{country['Perceptions of corruption']}", size='md'),
            ]

            return dmc.Flex(details, direction="column")

    return dmc.Flex(dmc.Text("Click on a country to see details", size="md"))


app.run(debug=True)
