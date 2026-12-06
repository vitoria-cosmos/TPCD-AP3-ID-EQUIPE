import altair as alt
import pandas as pd

from processamento.data_wrangler import MACRO_AREA_COLORS


def criar_grafico_edicoes_por_autor_subject(
    df_plot: pd.DataFrame,
    author_order: list[str],
    height: int = 460,
) -> alt.Chart:
    """
    Cria um gráfico de barras empilhadas onde cada barra é um autor,
    cada fatia é um subject e a cor representa a macroárea correlata.
    """
    domains = list(MACRO_AREA_COLORS.keys())
    ranges = [MACRO_AREA_COLORS[area] for area in domains]

    return (
        alt.Chart(df_plot)
        .mark_bar(stroke="white", strokeWidth=0.8)
        .encode(
            x=alt.X(
                "author:N",
                sort=author_order,
                title="Autor (ordenado por relevância)",
            ),
            y=alt.Y(
                "total_editions:Q",
                stack="zero",
                title="Quantidade de Edições Publicadas",
            ),
            color=alt.Color(
                "macro_area:N",
                scale=alt.Scale(domain=domains, range=ranges),
                title="Área Correlata",
            ),
            order=alt.Order("subject:N"),
            tooltip=[
                alt.Tooltip("author:N", title="Autor"),
                alt.Tooltip("subject:N", title="Subject"),
                alt.Tooltip("macro_area:N", title="Área Correlata"),
                alt.Tooltip("total_editions:Q", title="Edições"),
                alt.Tooltip("book_count:Q", title="Obras"),
            ],
        )
        .properties(height=height)
    )


def criar_grafico_scatter_autores_idiomas(
    df_scatter: pd.DataFrame,
    height: int = 460,
) -> alt.LayerChart:
    """
    Cria um scatter plot com rótulos onde cada ponto é um autor:
    eixo X = quantidade de publicações; eixo Y = quantidade de línguas diferentes.
    """
    points = (
        alt.Chart(df_scatter)
        .mark_circle(size=140, opacity=0.85)
        .encode(
            x=alt.X(
                "total_editions:Q",
                title="Quantidade de Publicações",
            ),
            y=alt.Y(
                "unique_languages_count:Q",
                title="Quantidade de Línguas Diferentes",
            ),
            color=alt.Color("author:N", title="Autor"),
            tooltip=[
                alt.Tooltip("author:N", title="Autor"),
                alt.Tooltip("total_editions:Q", title="Total de Publicações"),
                alt.Tooltip("unique_languages_count:Q", title="Línguas Diferentes"),
                alt.Tooltip("books_count:Q", title="Obras Analisadas"),
                alt.Tooltip("languages_list:N", title="Idiomas (ISO)"),
            ],
        )
    )

    labels = (
        alt.Chart(df_scatter)
        .mark_text(align="left", dx=8, dy=-4, fontSize=11)
        .encode(
            x="total_editions:Q",
            y="unique_languages_count:Q",
            text="author:N",
        )
    )

    return (points + labels).properties(height=height)

