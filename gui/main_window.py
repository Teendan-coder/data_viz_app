from PyQt5.QtWidgets import QMainWindow, QWidget, QHBoxLayout, QApplication
from .chart_view import ChartView
from .controls_panel import ControlsPanel
import sys

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Data Visualization App (Prototype)')
        self.setGeometry(100, 100, 1100, 700)

        central = QWidget()
        layout = QHBoxLayout(central)

        self.chart_view = ChartView()
        self.controls = ControlsPanel(self.chart_view)

        layout.addWidget(self.controls, 2)
        layout.addWidget(self.chart_view, 5)

        self.setCentralWidget(central)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    w = MainWindow()
    w.show()
    sys.exit(app.exec_())
