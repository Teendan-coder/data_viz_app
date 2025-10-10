# data_viz_app/core/chart_generator.py
"""
Chart generation utilities for the Data Viz App.

Provides plotting functions that accept a Matplotlib Axes and a pandas DataFrame,
with optional secondary (right-hand) Y-axis support and robust, deduplicated legends.

Functions:
- plot_line, plot_bar, plot_histogram, plot_pie

Each plotting function signature:
    plot_*(ax, df, ..., title=None, color=None, style=None,
           xlim=None, ylim=None, secondary_y=None, secondary_kind=None,
           secondary_color=None, secondary_ylim=None, xlabel=None, ylabel=None, **kwargs)

Notes:
- Secondary axis is created with ax.twinx() when `secondary_y` is provided.
- Legends from primary and secondary axes are merged with deduplication.
"""
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import pandas as pd

# set a sensible default style for seaborn (can be overridden per-plot via style arg)
sns.set(style='whitegrid')


def _apply_style_and_limits(ax, style=None, xlim=None, ylim=None):
    """Apply seaborn style and axis limits to the provided Axes."""
    if style:
        try:
            sns.set_style(style)
        except Exception:
            # Non-fatal if style name invalid
            pass
    if xlim:
        try:
            ax.set_xlim(xlim)
        except Exception:
            pass
    if ylim:
        try:
            ax.set_ylim(ylim)
        except Exception:
            pass


def _merge_legends(ax, ax2=None, loc='best', bbox_outside=False):
    """
    Combine legends from ax and optional ax2 into a single deduplicated legend.

    Parameters
    ----------
    ax : matplotlib.axes.Axes
        The primary axis (legend will be attached to this axis).
    ax2 : matplotlib.axes.Axes or None
        Secondary axis (e.g., from ax.twinx()) to pull legend entries from.
    loc : str
        Legend location string (passed to ax.legend).
    bbox_outside : bool
        If True, place legend outside the plot on the right (bbox_to_anchor).
    """
    # Gather handles/labels from primary
    handles, labels = ax.get_legend_handles_labels()
    # Append from secondary if provided
    if ax2 is not None:
        h2, l2 = ax2.get_legend_handles_labels()
        handles += h2
        labels += l2

    # Deduplicate while preserving order; skip empty labels
    seen = set()
    unique_handles = []
    unique_labels = []
    for h, lab in zip(handles, labels):
        if not lab or str(lab).strip() == '':
            continue
        lab_str = str(lab).strip()
        if lab_str in seen:
            continue
        seen.add(lab_str)
        unique_handles.append(h)
        unique_labels.append(lab_str)

    if not unique_handles:
        return

    try:
        if bbox_outside:
            # Place legend outside the axes to the right
            ax.legend(unique_handles, unique_labels, loc='upper left',
                      bbox_to_anchor=(1.02, 1), borderaxespad=0.)
        else:
            ax.legend(unique_handles, unique_labels, loc=loc)
    except Exception:
        # Fallback to default placement
        ax.legend(unique_handles, unique_labels, loc='best')


def _ensure_numeric_series(df, col):
    """
    Return a numeric Series for column `col` by coercing if necessary.
    If coercion fails, returns the original series.
    """
    s = df[col]
    if pd.api.types.is_numeric_dtype(s):
        return s
    try:
        return pd.to_numeric(s, errors='coerce')
    except Exception:
        return s


def plot_line(ax, df, x_col, y_col, title=None, color=None, style=None,
              xlim=None, ylim=None, secondary_y=None, secondary_kind=None,
              secondary_color=None, secondary_ylim=None, xlabel=None, ylabel=None, **kwargs):
    """
    Plot a line chart on ax. Optionally plot a secondary series on a twin Y-axis.

    Raises a ValueError if required columns are missing.
    """
    ax.clear()

    # Validate columns
    if x_col not in df.columns or y_col not in df.columns:
        raise ValueError(f"Columns not found in DataFrame: {x_col}, {y_col}")

    x_ser = df[x_col]
    y_ser = _ensure_numeric_series(df, y_col)

    # Main line
    sns.lineplot(x=x_ser, y=y_ser, ax=ax, marker='o', color=color, label=str(y_col))

    if title:
        ax.set_title(title)
    ax.set_xlabel(xlabel if xlabel else x_col)
    ax.set_ylabel(ylabel if ylabel else str(y_col))

    _apply_style_and_limits(ax, style=style, xlim=xlim, ylim=ylim)

    # Secondary axis handling
    if secondary_y:
        if secondary_y not in df.columns:
            raise ValueError(f"Secondary column '{secondary_y}' not found in DataFrame.")
        ax2 = ax.twinx()
        sec_ser = _ensure_numeric_series(df, secondary_y)
        if secondary_kind == 'bar':
            sns.barplot(x=x_ser, y=sec_ser, ax=ax2, alpha=0.6, color=secondary_color, label=str(secondary_y))
        else:
            sns.lineplot(x=x_ser, y=sec_ser, ax=ax2, marker='s', color=secondary_color, label=str(secondary_y))
        ax2.set_ylabel(str(secondary_y))
        if secondary_ylim:
            try:
                ax2.set_ylim(secondary_ylim)
            except Exception:
                pass
        # Merge legends and prefer placing outside for clarity
        _merge_legends(ax, ax2, loc='best', bbox_outside=True)


def plot_bar(ax, df, x_col, y_col, title=None, color=None, style=None,
             xlim=None, ylim=None, secondary_y=None, secondary_kind=None,
             secondary_color=None, secondary_ylim=None, xlabel=None, ylabel=None, **kwargs):
    """
    Plot a bar chart on ax. Optionally plot a secondary series on a twin Y-axis.
    """
    ax.clear()
    if x_col not in df.columns or y_col not in df.columns:
        raise ValueError(f"Columns not found in DataFrame: {x_col}, {y_col}")

    sns.barplot(x=x_col, y=y_col, data=df, ax=ax, color=color, label=str(y_col))

    if title:
        ax.set_title(title)
    ax.set_xlabel(xlabel if xlabel else x_col)
    ax.set_ylabel(ylabel if ylabel else str(y_col))

    _apply_style_and_limits(ax, style=style, xlim=xlim, ylim=ylim)

    if secondary_y:
        if secondary_y not in df.columns:
            raise ValueError(f"Secondary column '{secondary_y}' not found in DataFrame.")
        ax2 = ax.twinx()
        sec_ser = _ensure_numeric_series(df, secondary_y)
        if secondary_kind == 'line':
            sns.lineplot(x=df[x_col], y=sec_ser, ax=ax2, marker='o', color=secondary_color, label=str(secondary_y))
        else:
            sns.barplot(x=x_col, y=secondary_y, data=df, ax=ax2, alpha=0.6, color=secondary_color, label=str(secondary_y))
        ax2.set_ylabel(str(secondary_y))
        if secondary_ylim:
            try:
                ax2.set_ylim(secondary_ylim)
            except Exception:
                pass
        _merge_legends(ax, ax2, loc='best', bbox_outside=True)


def plot_histogram(ax, df, col, title=None, color=None, style=None,
                   xlim=None, ylim=None, xlabel=None, **kwargs):
    """
    Plot a histogram for `col`.
    """
    ax.clear()
    if col not in df.columns:
        raise ValueError(f"Column '{col}' not found for histogram.")

    sns.histplot(df[col].dropna(), kde=False, ax=ax, color=color)
    if title:
        ax.set_title(title)
    ax.set_xlabel(xlabel if xlabel else col)
    ax.set_ylabel('Count')
    _apply_style_and_limits(ax, style=style, xlim=xlim, ylim=ylim)


def plot_pie(ax, df, labels_col, values_col, title=None, style=None, **kwargs):
    """
    Plot a pie chart from aggregated values.
    """
    ax.clear()
    if labels_col not in df.columns or values_col not in df.columns:
        raise ValueError(f"Columns not found for pie: {labels_col}, {values_col}")

    grouped = df.groupby(labels_col)[values_col].sum()
    ax.pie(grouped.values, labels=grouped.index, autopct='%1.1f%%', startangle=90)
    if title:
        ax.set_title(title)
    ax.axis('equal')
