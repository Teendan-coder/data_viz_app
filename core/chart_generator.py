import matplotlib.pyplot as plt
import seaborn as sns

sns.set(style='whitegrid')

def plot_bar(ax, df, x_col, y_col, **kwargs):
    ax.clear()
    sns.barplot(x=x_col, y=y_col, data=df, ax=ax)
    ax.set_title(kwargs.get('title', 'Bar Chart'))
    ax.set_xlabel(x_col)
    ax.set_ylabel(y_col)

def plot_line(ax, df, x_col, y_col, **kwargs):
    ax.clear()
    sns.lineplot(x=x_col, y=y_col, data=df, ax=ax, marker='o')
    ax.set_title(kwargs.get('title', 'Line Plot'))
    ax.set_xlabel(x_col)
    ax.set_ylabel(y_col)

def plot_histogram(ax, df, col, **kwargs):
    ax.clear()
    sns.histplot(df[col].dropna(), kde=False, ax=ax)
    ax.set_title(kwargs.get('title', 'Histogram'))
    ax.set_xlabel(col)
    ax.set_ylabel('Count')

def plot_pie(ax, df, labels_col, values_col, **kwargs):
    ax.clear()
    data = df.groupby(labels_col)[values_col].sum()
    ax.pie(data, labels=data.index, autopct='%1.1f%%', startangle=90)
    ax.set_title(kwargs.get('title', 'Pie Chart'))
    ax.axis('equal')
