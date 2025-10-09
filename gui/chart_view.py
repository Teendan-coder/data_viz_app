from PyQt5.QtWidgets import QWidget, QVBoxLayout, QSizePolicy
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

class ChartView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.figure = Figure(constrained_layout=True)
        self.canvas = FigureCanvas(self.figure)
        self.canvas.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.canvas.updateGeometry()

        layout = QVBoxLayout()
        layout.addWidget(self.canvas)
        layout.setContentsMargins(4,4,4,4)
        self.setLayout(layout)

    def _compute_figsize(self, nrows, ncols, per_panel=(4,3)):
        pw, ph = per_panel
        width = max(6, ncols * pw)
        height = max(4, nrows * ph)
        return (width, height)

    def render_single(self, plot_func, df, **kwargs):
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        plot_func(ax, df, **kwargs)
        self.canvas.draw_idle()

    def render_multi(self, panels, df, nrows=1, ncols=1):
        figsize = self._compute_figsize(nrows, ncols, per_panel=(4,3))
        self.figure.set_size_inches(figsize, forward=True)
        self.figure.clear()
        axes = self.figure.subplots(nrows=nrows, ncols=ncols, squeeze=False)
        axes_list = [ax for row in axes for ax in row]
        for i, ax in enumerate(axes_list):
            if i < len(panels):
                p = panels[i]
                plot_func = p.get('plot_func')
                kwargs = p.get('kwargs', {})
                try:
                    plot_func(ax, df, **kwargs)
                except Exception as e:
                    ax.clear()
                    ax.text(0.5, 0.5, f'Error plotting panel {i+1}:\\n{e}',
                            ha='center', va='center', wrap=True)
            else:
                ax.set_visible(False)
        self.canvas.draw_idle()
