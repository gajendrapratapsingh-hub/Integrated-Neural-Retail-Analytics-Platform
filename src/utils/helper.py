
"""
NeuralRetail AI - Common Helper Utilities
------------------------------------------
Reusable chart styling functions for all six
machine learning modules and Streamlit dashboards.
"""

import plotly.graph_objects as go
import matplotlib.pyplot as plt


# ==========================================================
# NEURALRETAIL COLOR CONFIGURATION
# ==========================================================

COLORS = {
    "text": "#172033",
    "title": "#111827",
    "axis": "#334155",
    "grid": "#D1D5DB",
    "background": "#FFFFFF",
    "muted": "#475569",
    "accent": "#2563EB",
}


# ==========================================================
# PLOTLY CHART STYLING
# ==========================================================

def apply_dark_chart_style(fig):
    """
    Apply consistent dark labels and readable styling
    to a Plotly figure.

    Works with line, bar, scatter, pie and other
    Plotly chart types.
    """

    fig.update_layout(
        font=dict(
            family="Arial, sans-serif",
            size=13,
            color=COLORS["text"]
        ),

        title_font=dict(
            family="Arial, sans-serif",
            size=19,
            color=COLORS["title"]
        ),

        legend=dict(
            font=dict(
                family="Arial",
                size=12,
                color=COLORS["text"]
            ),
            bgcolor="rgba(255,255,255,0.85)",
            bordercolor="#CBD5E1",
            borderwidth=1
        ),

        paper_bgcolor="rgba(255,255,255,0)",
        plot_bgcolor=COLORS["background"],

        margin=dict(
            l=65,
            r=35,
            t=65,
            b=65
        ),

        hoverlabel=dict(
            bgcolor="#111827",
            font=dict(
                color="#FFFFFF",
                size=13
            )
        )
    )

    # X-axis styling
    fig.update_xaxes(
        title_font=dict(
            color=COLORS["title"],
            size=15
        ),

        tickfont=dict(
            color=COLORS["text"],
            size=12
        ),

        showline=True,
        linecolor=COLORS["axis"],
        linewidth=1.5,

        showgrid=True,
        gridcolor=COLORS["grid"],
        gridwidth=1,

        zeroline=True,
        zerolinecolor="#64748B"
    )

    # Y-axis styling
    fig.update_yaxes(
        title_font=dict(
            color=COLORS["title"],
            size=15
        ),

        tickfont=dict(
            color=COLORS["text"],
            size=12
        ),

        showline=True,
        linecolor=COLORS["axis"],
        linewidth=1.5,

        showgrid=True,
        gridcolor=COLORS["grid"],
        gridwidth=1,

        zeroline=True,
        zerolinecolor="#64748B"
    )

    return fig


# ==========================================================
# MATPLOTLIB CHART STYLING
# ==========================================================

def apply_matplotlib_dark_style(ax):
    """
    Apply dark axis labels, tick values and titles
    to a Matplotlib Axes object.
    """

    ax.set_title(
        ax.get_title(),
        color=COLORS["title"],
        fontsize=15,
        fontweight="bold"
    )

    ax.xaxis.label.set_color(COLORS["title"])
    ax.yaxis.label.set_color(COLORS["title"])

    ax.tick_params(
        axis="both",
        colors=COLORS["text"],
        labelsize=11
    )

    # Axis borders
    for spine in ax.spines.values():
        spine.set_color(COLORS["axis"])
        spine.set_linewidth(1.2)

    # Grid lines
    ax.grid(
        True,
        color=COLORS["grid"],
        linestyle="-",
        linewidth=0.7,
        alpha=0.8
    )

    # Legend styling
    legend = ax.get_legend()

    if legend is not None:
        legend.get_frame().set_facecolor("#FFFFFF")
        legend.get_frame().set_edgecolor("#CBD5E1")

        for text in legend.get_texts():
            text.set_color(COLORS["text"])

    return ax


# ==========================================================
# MATPLOTLIB FIGURE STYLING
# ==========================================================

def apply_matplotlib_figure_style(fig):
    """
    Apply consistent styling to every subplot
    in a Matplotlib figure.
    """

    fig.patch.set_facecolor("#FFFFFF")

    for ax in fig.axes:
        apply_matplotlib_dark_style(ax)

    fig.tight_layout()

    return fig


# ==========================================================
# STREAMLIT PLOTLY DISPLAY
# ==========================================================

def display_plotly_chart(fig, use_container_width=True):
    """
    Apply dark styling and display a Plotly chart
    directly in Streamlit.
    """

    import streamlit as st

    fig = apply_dark_chart_style(fig)

    st.plotly_chart(
        fig,
        use_container_width=use_container_width
    )


# ==========================================================
# STREAMLIT MATPLOTLIB DISPLAY
# ==========================================================

def display_matplotlib_chart(fig):
    """
    Apply dark styling and display a Matplotlib chart
    directly in Streamlit.
    """

    import streamlit as st

    fig = apply_matplotlib_figure_style(fig)

    st.pyplot(
        fig,
        use_container_width=True
    )

    plt.close(fig)
