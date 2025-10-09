from PyQt5.QtWidgets import QMainWindow, QWidget, QHBoxLayout
from .chart_view import ChartView
from .controls_panel import ControlsPanel

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Data Visualization App (Prototype)')
        self.setGeometry(100, 100, 1200, 800)

        central = QWidget()
        layout = QHBoxLayout(central)

        self.chart_view = ChartView()
        self.controls = ControlsPanel(self.chart_view)

        layout.addWidget(self.controls, 2)
        layout.addWidget(self.chart_view, 5)

        self.chart_view.setMinimumSize(640, 480)

        self.setCentralWidget(central)
