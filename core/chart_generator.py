import matplotlib.pyplot as plt
import seaborn as sns

sns.set(style='whitegrid')

def _apply_style_and_limits(ax, style=None, xlim=None, ylim=None):
    if style:
        try:
            sns.set_style(style)
        except Exception:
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

def plot_bar(ax, df, x_col, y_col, title=None, color=None, style=None, xlim=None, ylim=None, **kwargs):
    ax.clear()
    sns.barplot(x=x_col, y=y_col, data=df, ax=ax, color=color)
    if title:
        ax.set_title(title)
    ax.set_xlabel(x_col)
    ax.set_ylabel(y_col)
    _apply_style_and_limits(ax, style=style, xlim=xlim, ylim=ylim)

def plot_line(ax, df, x_col, y_col, title=None, color=None, style=None, xlim=None, ylim=None, **kwargs):
    ax.clear()
    sns.lineplot(x=x_col, y=y_col, data=df, ax=ax, marker='o', color=color)
    if title:
        ax.set_title(title)
    ax.set_xlabel(x_col)
    ax.set_ylabel(y_col)
    _apply_style_and_limits(ax, style=style, xlim=xlim, ylim=ylim)

def plot_histogram(ax, df, col, title=None, color=None, style=None, xlim=None, ylim=None, **kwargs):
    ax.clear()
    sns.histplot(df[col].dropna(), kde=False, ax=ax, color=color)
    if title:
        ax.set_title(title)
    ax.set_xlabel(col)
    ax.set_ylabel('Count')
    _apply_style_and_limits(ax, style=style, xlim=xlim, ylim=ylim)

def plot_pie(ax, df, labels_col, values_col, title=None, style=None, **kwargs):
    ax.clear()
    data = df.groupby(labels_col)[values_col].sum()
    ax.pie(data, labels=data.index, autopct='%1.1f%%', startangle=90)
    if title:
        ax.set_title(title)
    ax.axis('equal')
