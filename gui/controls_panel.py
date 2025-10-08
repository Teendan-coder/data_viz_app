# gui/controls_panel.py
from PyQt5.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, QPushButton,
                             QLabel, QComboBox, QLineEdit, QFileDialog,
                             QTextEdit, QListWidget, QListWidgetItem, QSpinBox)
from PyQt5.QtCore import Qt
import pandas as pd
from core import data_loader, config_manager, export_manager, chart_generator

class ControlsPanel(QWidget):
    def __init__(self, chart_view, parent=None):
        super().__init__(parent)
        self.chart_view = chart_view
        self.df = pd.DataFrame()
        # panels: list of panel specs (dict)
        self.panels = []

        main_layout = QVBoxLayout()

        # File controls
        file_layout = QHBoxLayout()
        self.load_btn = QPushButton('Load CSV/Excel')
        self.load_btn.clicked.connect(self.load_file)
        file_layout.addWidget(self.load_btn)

        self.save_config_btn = QPushButton('Save Config')
        self.save_config_btn.clicked.connect(self.save_config)
        file_layout.addWidget(self.save_config_btn)

        self.load_config_btn = QPushButton('Load Config')
        self.load_config_btn.clicked.connect(self.load_config)
        file_layout.addWidget(self.load_config_btn)

        main_layout.addLayout(file_layout)

        # Layout control (rows x cols)
        layout_layout = QHBoxLayout()
        layout_layout.addWidget(QLabel('Rows:'))
        self.rows_spin = QSpinBox()
        self.rows_spin.setMinimum(1)
        self.rows_spin.setValue(1)
        layout_layout.addWidget(self.rows_spin)

        layout_layout.addWidget(QLabel('Cols:'))
        self.cols_spin = QSpinBox()
        self.cols_spin.setMinimum(1)
        self.cols_spin.setValue(1)
        layout_layout.addWidget(self.cols_spin)

        main_layout.addLayout(layout_layout)

        # Panel list and buttons
        panel_header = QLabel('Panels (order = left->right, top->bottom):')
        main_layout.addWidget(panel_header)

        pnl_layout = QHBoxLayout()
        self.panel_list = QListWidget()
        pnl_layout.addWidget(self.panel_list)

        pnl_buttons = QVBoxLayout()
        self.add_panel_btn = QPushButton('Add Panel')
        self.add_panel_btn.clicked.connect(self.add_panel_dialog)
        pnl_buttons.addWidget(self.add_panel_btn)

        self.remove_panel_btn = QPushButton('Remove Selected')
        self.remove_panel_btn.clicked.connect(self.remove_selected_panel)
        pnl_buttons.addWidget(self.remove_panel_btn)

        self.edit_panel_btn = QPushButton('Edit Selected')
        self.edit_panel_btn.clicked.connect(self.edit_selected_panel)
        pnl_buttons.addWidget(self.edit_panel_btn)

        pnl_buttons.addStretch()
        pnl_layout.addLayout(pnl_buttons)
        main_layout.addLayout(pnl_layout)

        # Quick inputs for small edits (X, Y, Title)
        quick_layout = QHBoxLayout()
        quick_layout.addWidget(QLabel('X:'))
        self.x_input = QLineEdit()
        quick_layout.addWidget(self.x_input)

        quick_layout.addWidget(QLabel('Y:'))
        self.y_input = QLineEdit()
        quick_layout.addWidget(self.y_input)

        quick_layout.addWidget(QLabel('Title:'))
        self.title_input = QLineEdit()
        quick_layout.addWidget(self.title_input)

        main_layout.addLayout(quick_layout)

        # Plot and Export buttons
        action_layout = QHBoxLayout()
        self.plot_multi_btn = QPushButton('Plot Multi')
        self.plot_multi_btn.clicked.connect(self.plot_multi)
        action_layout.addWidget(self.plot_multi_btn)

        self.export_btn = QPushButton('Export Figure')
        self.export_btn.clicked.connect(self.export_figure)
        action_layout.addWidget(self.export_btn)

        main_layout.addLayout(action_layout)

        # Data preview
        self.preview = QTextEdit()
        self.preview.setReadOnly(True)
        main_layout.addWidget(QLabel('Data preview (first 10 rows):'))
        main_layout.addWidget(self.preview)

        self.setLayout(main_layout)

    def load_file(self):
        path, _ = QFileDialog.getOpenFileName(self, 'Open File', '', 'CSV Files (*.csv);;Excel Files (*.xlsx *.xls)')
        if path:
            try:
                if path.lower().endswith('.csv'):
                    self.df = data_loader.load_csv(path)
                else:
                    self.df = data_loader.load_excel(path)
                self.preview.setPlainText(self.df.head(10).to_string())
            except Exception as e:
                self.preview.setPlainText(f'Error loading file: {e}')

    def add_panel_dialog(self):
        """
        Simple inline dialog using the quick inputs:
        - User chooses chart type from a mini combobox that we show inline (for simplicity).
        """
        # Build a minimal inline panel-editor widget popped as a dialog would be better,
        # but for brevity we re-use the quick inputs: user must fill X, Y and Title, and choose type.
        # To simplify, open a QFileDialog for selecting type is not appropriate; instead present a small modal approach.
        # Here we'll open a simple input sequence: ask chart type via QComboBox in a temporary widget.
        from PyQt5.QtWidgets import QDialog, QVBoxLayout, QComboBox, QPushButton, QMessageBox

        dlg = QDialog(self)
        dlg.setWindowTitle('Add Panel')
        layout = QVBoxLayout(dlg)

        layout.addWidget(QLabel('Chart Type:'))
        type_combo = QComboBox()
        type_combo.addItems(['bar', 'line', 'histogram', 'pie'])
        layout.addWidget(type_combo)

        layout.addWidget(QLabel('X column (for histogram put the column name):'))
        x_line = QLineEdit()
        layout.addWidget(x_line)

        layout.addWidget(QLabel('Y column (not required for histogram):'))
        y_line = QLineEdit()
        layout.addWidget(y_line)

        layout.addWidget(QLabel('Panel Title:'))
        t_line = QLineEdit()
        layout.addWidget(t_line)

        btn_layout = QHBoxLayout()
        ok = QPushButton('Add')
        cancel = QPushButton('Cancel')
        btn_layout.addWidget(ok)
        btn_layout.addWidget(cancel)
        layout.addLayout(btn_layout)

        def do_add():
            ctype = type_combo.currentText()
            x = x_line.text().strip()
            y = y_line.text().strip()
            title = t_line.text().strip()
            # create panel spec
            panel = {'type': ctype, 'x': x, 'y': y, 'title': title}
            self._append_panel(panel)
            dlg.accept()

        ok.clicked.connect(do_add)
        cancel.clicked.connect(dlg.reject)

        dlg.exec_()

    def _append_panel(self, panel):
        """Internal: append to panels list and update list widget"""
        # attach actual function and kwargs mapping now
        plot_func, kwargs = self._resolve_plot_function_and_kwargs(panel)
        panel_entry = {'type': panel['type'], 'x': panel.get('x',''), 'y': panel.get('y',''), 'title': panel.get('title',''),
                       'plot_func': plot_func, 'kwargs': kwargs}
        self.panels.append(panel_entry)
        display_text = f"{panel_entry['type'].upper()} | X:{panel_entry['x']} Y:{panel_entry['y']} Title:{panel_entry['title']}"
        self.panel_list.addItem(display_text)

    def _resolve_plot_function_and_kwargs(self, panel):
        """
        Map panel dict to the actual plot function in core.chart_generator and build kwargs.
        """
        ctype = panel.get('type')
        x = panel.get('x','')
        y = panel.get('y','')
        title = panel.get('title','')

        kwargs = {}
        # chart_generator functions expect signature: plot_x(ax, df, x_col, y_col?, title=...)
        if ctype == 'bar':
            plot_func = chart_generator.plot_bar
            kwargs = {'x_col': x, 'y_col': y, 'title': title}
        elif ctype == 'line':
            plot_func = chart_generator.plot_line
            kwargs = {'x_col': x, 'y_col': y, 'title': title}
        elif ctype == 'histogram':
            plot_func = chart_generator.plot_histogram
            kwargs = {'col': x, 'title': title}
        elif ctype == 'pie':
            plot_func = chart_generator.plot_pie
            kwargs = {'labels_col': x, 'values_col': y, 'title': title}
        else:
            # fallback: line
            plot_func = chart_generator.plot_line
            kwargs = {'x_col': x, 'y_col': y, 'title': title}
        return plot_func, kwargs

    def remove_selected_panel(self):
        idx = self.panel_list.currentRow()
        if idx >= 0 and idx < len(self.panels):
            self.panels.pop(idx)
            self.panel_list.takeItem(idx)

    def edit_selected_panel(self):
        idx = self.panel_list.currentRow()
        if idx < 0 or idx >= len(self.panels):
            return
        # Load panel into quick inputs for editing
        p = self.panels[idx]
        self.x_input.setText(p.get('x',''))
        self.y_input.setText(p.get('y',''))
        self.title_input.setText(p.get('title',''))
        # After edit, user should click "Add Panel" to add a new panel based on inputs, then remove the old one.
        # (For brevity, full modal edit flow is not implemented.)
        # Inform user
        from PyQt5.QtWidgets import QMessageBox
        QMessageBox.information(self, "Edit Panel",
                                "Loaded selected panel into quick fields. Edit X/Y/Title then click 'Add Panel' to add new panel. Remove old panel manually.")

    def plot_multi(self):
        if self.df is None or self.df.empty:
            self.preview.setPlainText('Load a dataset first.')
            return
        nrows = self.rows_spin.value()
        ncols = self.cols_spin.value()
        # call chart_view.render_multi with panels list
        # panels already store plot_func and kwargs
        try:
            # ensure we have df as pandas DataFrame
            self.chart_view.render_multi(self.panels, self.df, nrows=nrows, ncols=ncols)
        except Exception as e:
            self.preview.setPlainText(f'Error plotting multi: {e}')

    def export_figure(self):
        path, _ = QFileDialog.getSaveFileName(self, 'Save Figure', '', 'PNG Files (*.png);;PDF Files (*.pdf)')
        if path:
            try:
                fig = self.chart_view.figure
                export_manager.export_figure(fig, path)
            except Exception as e:
                self.preview.setPlainText(f'Error exporting: {e}')

    def save_config(self):
        path, _ = QFileDialog.getSaveFileName(self, 'Save Config', '', 'JSON Files (*.json)')
        if path:
            cfg = {'panels': [{'type': p['type'], 'x': p['x'], 'y': p['y'], 'title': p['title']} for p in self.panels],
                   'rows': self.rows_spin.value(), 'cols': self.cols_spin.value()}
            try:
                config_manager.save_config(path, cfg)
            except Exception as e:
                self.preview.setPlainText(f'Error saving config: {e}')

    def load_config(self):
        path, _ = QFileDialog.getOpenFileName(self, 'Open Config', '', 'JSON Files (*.json)')
        if path:
            try:
                cfg = config_manager.load_config(path)
                self.panels = []
                self.panel_list.clear()
                for p in cfg.get('panels', []):
                    self._append_panel(p)
                self.rows_spin.setValue(cfg.get('rows',1))
                self.cols_spin.setValue(cfg.get('cols',1))
                self.preview.setPlainText('Config loaded. Click Plot Multi to render.')
            except Exception as e:
                self.preview.setPlainText(f'Error loading config: {e}')
