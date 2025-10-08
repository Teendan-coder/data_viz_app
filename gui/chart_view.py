# gui/chart_view.py
from PyQt5.QtWidgets import QWidget, QVBoxLayout
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

class ChartView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.figure = Figure(figsize=(8, 6))
        self.canvas = FigureCanvas(self.figure)

        layout = QVBoxLayout()
        layout.addWidget(self.canvas)
        self.setLayout(layout)

    def render_single(self, plot_func, df, **kwargs):
        """Render a single plot (keeps backward compatibility)."""
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        plot_func(ax, df, **kwargs)
        self.canvas.draw()

    def render_multi(self, panels, df, nrows=1, ncols=1):
        """
        panels: list of dicts, each dict = {'type': 'bar'/'line'/'histogram'/'pie',
                                           'x': 'colname', 'y': 'colname', 'title': '...'}
        df: pandas DataFrame
        nrows, ncols: integers for subplot grid
        """
        self.figure.clear()
        # create subplots grid
        axes = self.figure.subplots(nrows=nrows, ncols=ncols)
        # flatten axes to 1D list for easy indexing
        try:
            axes_list = axes.flatten()
        except AttributeError:
            # single Axes case (when nrows=ncols=1)
            axes_list = [axes]
        # mapping panel types to the expected function names is done in ControlsPanel
        # iterate panels and draw
        for i, ax in enumerate(axes_list):
            if i < len(panels):
                p = panels[i]
                plot_func = p.get('plot_func')  # function object passed by ControlsPanel
                # call plot_func(ax, df, ...) - keep signature consistent with chart_generator
                try:
                    # for histogram and pie the parameter usage differs (handled by ControlsPanel)
                    plot_func(ax, df, **p.get('kwargs', {}))
                except Exception as e:
                    ax.clear()
                    ax.text(0.5, 0.5, f'Error plotting panel {i+1}:\\n{e}',
                            ha='center', va='center', wrap=True)
            else:
                # hide unused axes
                ax.set_visible(False)
        self.canvas.draw()
