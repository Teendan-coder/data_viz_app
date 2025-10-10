# data_viz_app/gui/chart_view.py  (or wherever your ChartView class is)
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas

class ChartView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.figure, self.ax = plt.subplots(figsize=(6,4))
        self.canvas = FigureCanvas(self.figure)
        layout = QVBoxLayout(self)
        layout.addWidget(self.canvas)

    def render_multi(self, panels_to_plot, df, nrows=1, ncols=1, sharex=False, sharey=False):
        """
        panels_to_plot: list of {'plot_func': function, 'kwargs': dict}
        df: pandas.DataFrame
        """
        # compute a reasonable figsize; tweak as needed
        per_panel_w, per_panel_h = 4.0, 3.0
        figsize = (per_panel_w * ncols, per_panel_h * nrows)
        self.figure.set_size_inches(figsize, forward=True)
        self.figure.clf()
        axes = self.figure.subplots(nrows=nrows, ncols=ncols, squeeze=False, sharex=sharex, sharey=sharey)

        total = len(panels_to_plot)
        idx = 0
        for r in range(nrows):
            for c in range(ncols):
                ax = axes[r][c]
                if idx < total:
                    task = panels_to_plot[idx]
                    plot_func = task['plot_func']
                    kwargs = dict(task.get('kwargs', {}))  # copy
                    try:
                        # PASS the df and ax to the plotting function
                        plot_func(ax, df, **kwargs)
                    except Exception as e:
                        ax.clear()
                        ax.text(0.5, 0.5, f'Plot error:\\n{e}', ha='center', va='center', wrap=True)
                    idx += 1
                else:
                    ax.axis('off')
        self.figure.tight_layout()
        self.canvas.draw()
        # store last figure for export
        self.figure_canvas = self.canvas
        self.figure_obj = self.figure
