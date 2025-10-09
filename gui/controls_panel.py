from PyQt5.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, QPushButton,
                             QLabel, QComboBox, QLineEdit, QFileDialog,
                             QTextEdit, QListWidget, QSpinBox, QDialog,
                             QColorDialog, QFormLayout, QMessageBox, QListWidgetItem)
from PyQt5.QtCore import Qt
import pandas as pd
import uuid, os, json
from core import data_loader, config_manager, export_manager, chart_generator

TEMPLATE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'templates')
if not os.path.exists(TEMPLATE_DIR):
    os.makedirs(TEMPLATE_DIR, exist_ok=True)

def _make_display_text(panel):
    return f"{panel['type'].upper()} | X:{panel.get('x','')} Y:{panel.get('y','')} Title:{panel.get('title','')}"

class PanelDialog(QDialog):
    def __init__(self, parent=None, panel=None, df_columns=None):
        super().__init__(parent)
        self.setWindowTitle('Panel Editor')
        self.setModal(True)
        self.panel = panel or {}
        self.df_columns = df_columns or []

        self.layout = QVBoxLayout(self)
        form = QFormLayout()

        self.type_cb = QComboBox()
        self.type_cb.addItems(['bar', 'line', 'histogram', 'pie'])
        form.addRow(QLabel('Chart Type:'), self.type_cb)

        self.x_input = QLineEdit(self.panel.get('x',''))
        form.addRow(QLabel('X column:'), self.x_input)

        self.y_input = QLineEdit(self.panel.get('y',''))
        form.addRow(QLabel('Y column (not needed for histogram):'), self.y_input)

        self.title_input = QLineEdit(self.panel.get('title',''))
        form.addRow(QLabel('Title:'), self.title_input)

        self.color_btn = QPushButton('Choose Color')
        self.color_display = QLineEdit(self.panel.get('color',''))
        self.color_display.setReadOnly(True)
        color_h = QHBoxLayout()
        color_h.addWidget(self.color_btn)
        color_h.addWidget(self.color_display)
        form.addRow(QLabel('Color:'), color_h)
        self.color_btn.clicked.connect(self.choose_color)

        self.style_cb = QComboBox()
        self.style_cb.addItems(['whitegrid','darkgrid','white','ticks','dark'])
        self.style_cb.setCurrentText(self.panel.get('style','whitegrid'))
        form.addRow(QLabel('Style:'), self.style_cb)

        self.xmin = QLineEdit(self.panel.get('xlim_min',''))
        self.xmax = QLineEdit(self.panel.get('xlim_max',''))
        self.ymin = QLineEdit(self.panel.get('ylim_min',''))
        self.ymax = QLineEdit(self.panel.get('ylim_max',''))
        form.addRow(QLabel('Xmin:'), self.xmin)
        form.addRow(QLabel('Xmax:'), self.xmax)
        form.addRow(QLabel('Ymin:'), self.ymin)
        form.addRow(QLabel('Ymax:'), self.ymax)

        self.layout.addLayout(form)

        btn_h = QHBoxLayout()
        self.ok = QPushButton('OK')
        self.cancel = QPushButton('Cancel')
        btn_h.addWidget(self.ok)
        btn_h.addWidget(self.cancel)
        self.layout.addLayout(btn_h)

        self.ok.clicked.connect(self.accept)
        self.cancel.clicked.connect(self.reject)

        if panel:
            self.type_cb.setCurrentText(panel.get('type','bar'))
            self.x_input.setText(panel.get('x',''))
            self.y_input.setText(panel.get('y',''))
            self.title_input.setText(panel.get('title',''))
            self.color_display.setText(panel.get('color',''))
            self.style_cb.setCurrentText(panel.get('style','whitegrid'))
            self.xmin.setText(str(panel.get('xlim_min','')))
            self.xmax.setText(str(panel.get('xlim_max','')))
            self.ymin.setText(str(panel.get('ylim_min','')))
            self.ymax.setText(str(panel.get('ylim_max','')))

    def choose_color(self):
        col = QColorDialog.getColor()
        if col.isValid():
            self.color_display.setText(col.name())

    def get_panel(self):
        p = {
            'type': self.type_cb.currentText(),
            'x': self.x_input.text().strip(),
            'y': self.y_input.text().strip(),
            'title': self.title_input.text().strip(),
            'color': self.color_display.text().strip(),
            'style': self.style_cb.currentText(),
        }
        try:
            p['xlim_min'] = float(self.xmin.text()) if self.xmin.text()!='' else None
        except ValueError:
            p['xlim_min'] = None
        try:
            p['xlim_max'] = float(self.xmax.text()) if self.xmax.text()!='' else None
        except ValueError:
            p['xlim_max'] = None
        try:
            p['ylim_min'] = float(self.ymin.text()) if self.ymin.text()!='' else None
        except ValueError:
            p['ylim_min'] = None
        try:
            p['ylim_max'] = float(self.ymax.text()) if self.ymax.text()!='' else None
        except ValueError:
            p['ylim_max'] = None
        return p

class ControlsPanel(QWidget):
    def __init__(self, chart_view, parent=None):
        super().__init__(parent)
        self.chart_view = chart_view
        self.df = pd.DataFrame()
        self.panels = []
        self.panel_map = {}

        main_layout = QVBoxLayout()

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

        panel_header = QLabel('Panels (drag to reorder):')
        main_layout.addWidget(panel_header)

        pnl_layout = QHBoxLayout()
        self.panel_list = QListWidget()
        self.panel_list.setDragDropMode(QListWidget.InternalMove)
        self.panel_list.model().rowsMoved.connect(self.on_panels_reordered)
        pnl_layout.addWidget(self.panel_list)

        pnl_buttons = QVBoxLayout()
        self.add_panel_btn = QPushButton('Add Panel')
        self.add_panel_btn.clicked.connect(self.add_panel_dialog)
        pnl_buttons.addWidget(self.add_panel_btn)

        self.edit_panel_btn = QPushButton('Edit Selected')
        self.edit_panel_btn.clicked.connect(self.edit_selected_panel)
        pnl_buttons.addWidget(self.edit_panel_btn)

        self.remove_panel_btn = QPushButton('Remove Selected')
        self.remove_panel_btn.clicked.connect(self.remove_selected_panel)
        pnl_buttons.addWidget(self.remove_panel_btn)

        self.save_template_btn = QPushButton('Save Template')
        self.save_template_btn.clicked.connect(self.save_template)
        pnl_buttons.addWidget(self.save_template_btn)

        self.load_template_btn = QPushButton('Load Template')
        self.load_template_btn.clicked.connect(self.load_template)
        pnl_buttons.addWidget(self.load_template_btn)

        pnl_buttons.addStretch()
        pnl_layout.addLayout(pnl_buttons)
        main_layout.addLayout(pnl_layout)

        action_layout = QHBoxLayout()
        self.plot_multi_btn = QPushButton('Plot Multi')
        self.plot_multi_btn.clicked.connect(self.plot_multi)
        action_layout.addWidget(self.plot_multi_btn)

        self.export_btn = QPushButton('Export Figure')
        self.export_btn.clicked.connect(self.export_figure)
        action_layout.addWidget(self.export_btn)

        main_layout.addLayout(action_layout)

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
        dlg = PanelDialog(self, df_columns=list(self.df.columns) if hasattr(self.df, 'columns') else None)
        if dlg.exec_():
            panel = dlg.get_panel()
            if not self._validate_panel_columns(panel):
                return
            panel_id = str(uuid.uuid4())
            panel['id'] = panel_id
            panel['xlim'] = (panel.pop('xlim_min'), panel.pop('xlim_max')) if panel.get('xlim_min') is not None or panel.get('xlim_max') is not None else None
            panel['ylim'] = (panel.pop('ylim_min'), panel.pop('ylim_max')) if panel.get('ylim_min') is not None or panel.get('ylim_max') is not None else None
            self.panels.append(panel)
            self.panel_map[panel_id] = panel
            item = QListWidgetItem(_make_display_text(panel))
            item.setData(Qt.UserRole, panel_id)
            self.panel_list.addItem(item)

    def edit_selected_panel(self):
        idx = self.panel_list.currentRow()
        if idx < 0:
            return
        item = self.panel_list.item(idx)
        pid = item.data(Qt.UserRole)
        panel = self.panel_map.get(pid)
        dlg = PanelDialog(self, panel=panel, df_columns=list(self.df.columns) if hasattr(self.df, 'columns') else None)
        if dlg.exec_():
            new_panel = dlg.get_panel()
            if not self._validate_panel_columns(new_panel):
                return
            new_panel['id'] = pid
            new_panel['xlim'] = (new_panel.pop('xlim_min'), new_panel.pop('xlim_max')) if new_panel.get('xlim_min') is not None or new_panel.get('xlim_max') is not None else None
            new_panel['ylim'] = (new_panel.pop('ylim_min'), new_panel.pop('ylim_max')) if new_panel.get('ylim_min') is not None or new_panel.get('ylim_max') is not None else None
            self.panel_map[pid] = new_panel
            item.setText(_make_display_text(new_panel))

    def remove_selected_panel(self):
        idx = self.panel_list.currentRow()
        if idx >= 0:
            item = self.panel_list.takeItem(idx)
            pid = item.data(Qt.UserRole)
            if pid in self.panel_map:
                del self.panel_map[pid]
            self.panels = [p for p in self.panels if p.get('id') != pid]

    def _validate_panel_columns(self, panel):
        cols = list(self.df.columns) if hasattr(self.df, 'columns') else []
        ctype = panel.get('type')
        x = panel.get('x')
        y = panel.get('y')
        if ctype in ['bar','line','pie']:
            if not x or x not in cols:
                QMessageBox.warning(self, 'Validation Error', f"X column '{x}' not found in dataset.")
                return False
        if ctype in ['bar','line','pie']:
            if not y or y not in cols:
                QMessageBox.warning(self, 'Validation Error', f"Y column '{y}' not found in dataset.")
                return False
        if ctype == 'histogram':
            if not x or x not in cols:
                QMessageBox.warning(self, 'Validation Error', f"Column '{x}' not found for histogram.")
                return False
        return True

    def _sync_panels_from_listwidget(self):
        new_panels = []
        for i in range(self.panel_list.count()):
            item = self.panel_list.item(i)
            pid = item.data(Qt.UserRole)
            if pid in self.panel_map:
                new_panels.append(self.panel_map[pid])
        self.panels = new_panels

    def plot_multi(self):
        if not hasattr(self, 'df') or self.df is None or self.df.empty:
            self.preview.setPlainText('Load a dataset first.')
            return
        self._sync_panels_from_listwidget()
        count = len(self.panels)
        if count == 0:
            self.preview.setPlainText('Add at least one panel.')
            return
        rows = self.rows_spin.value()
        cols = self.cols_spin.value()
        if count > rows * cols:
            cols = max(1, cols)
            rows = -(-count // cols)
            self.rows_spin.setValue(rows)

        panels_to_plot = []
        for p in self.panels:
            plot_func, kwargs = self._resolve_plot_function_and_kwargs(p)
            if p.get('color'):
                kwargs['color'] = p.get('color')
            if p.get('style'):
                kwargs['style'] = p.get('style')
            if p.get('xlim'):
                kwargs['xlim'] = p.get('xlim')
            if p.get('ylim'):
                kwargs['ylim'] = p.get('ylim')
            panels_to_plot.append({'plot_func': plot_func, 'kwargs': kwargs})

        try:
            self.chart_view.render_multi(panels_to_plot, self.df, nrows=rows, ncols=cols)
        except Exception as e:
            self.preview.setPlainText(f'Error plotting multi: {e}')

    def _resolve_plot_function_and_kwargs(self, panel):
        ctype = panel.get('type')
        x = panel.get('x','')
        y = panel.get('y','')
        title = panel.get('title','')
        kwargs = {}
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
            plot_func = chart_generator.plot_line
            kwargs = {'x_col': x, 'y_col': y, 'title': title}
        return plot_func, kwargs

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
            cfg = {'panels': [{'type': p['type'], 'x': p.get('x',''), 'y': p.get('y',''), 'title': p.get('title',''),
                               'color': p.get('color',''), 'style': p.get('style',''), 'xlim': p.get('xlim'), 'ylim': p.get('ylim')} for p in self.panels],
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
                self.panel_map = {}
                self.panel_list.clear()
                for p in cfg.get('panels', []):
                    pid = str(uuid.uuid4())
                    p['id'] = pid
                    if p.get('xlim'):
                        p['xlim_min'] = p['xlim'][0] if p['xlim'] else None
                        p['xlim_max'] = p['xlim'][1] if p['xlim'] else None
                    if p.get('ylim'):
                        p['ylim_min'] = p['ylim'][0] if p['ylim'] else None
                        p['ylim_max'] = p['ylim'][1] if p['ylim'] else None
                    self.panel_map[pid] = p
                    self.panels.append(p)
                    item = QListWidgetItem(_make_display_text(p))
                    item.setData(Qt.UserRole, pid)
                    self.panel_list.addItem(item)
                self.rows_spin.setValue(cfg.get('rows',1))
                self.cols_spin.setValue(cfg.get('cols',1))
                self.preview.setPlainText('Config loaded. Click Plot Multi to render.')
            except Exception as e:
                self.preview.setPlainText(f'Error loading config: {e}')

    def save_template(self):
        name, _ = QFileDialog.getSaveFileName(self, 'Save Template As', TEMPLATE_DIR, 'JSON Files (*.json)')
        if name:
            try:
                tpl = {'panels': [{'type': p['type'], 'x': p.get('x',''), 'y': p.get('y',''), 'title': p.get('title',''),
                                  'color': p.get('color',''), 'style': p.get('style',''), 'xlim': p.get('xlim'), 'ylim': p.get('ylim')} for p in self.panels]}
                with open(name, 'w') as f:
                    json.dump(tpl, f, indent=2)
                self.preview.setPlainText(f'Template saved to {name}')
            except Exception as e:
                self.preview.setPlainText(f'Error saving template: {e}')

    def load_template(self):
        path, _ = QFileDialog.getOpenFileName(self, 'Load Template', TEMPLATE_DIR, 'JSON Files (*.json)')
        if path:
            try:
                with open(path, 'r') as f:
                    tpl = json.load(f)
                self.panels = []
                self.panel_map = {}
                self.panel_list.clear()
                for p in tpl.get('panels', []):
                    pid = str(uuid.uuid4())
                    p['id'] = pid
                    self.panel_map[pid] = p
                    self.panels.append(p)
                    item = QListWidgetItem(_make_display_text(p))
                    item.setData(Qt.UserRole, pid)
                    self.panel_list.addItem(item)
                self.preview.setPlainText(f'Template loaded from {path}')
            except Exception as e:
                self.preview.setPlainText(f'Error loading template: {e}')
    def on_panels_reordered(self, parent, start, end, destination, row):
        """Syncs internal panel list and map after drag-and-drop reorder in QListWidget."""
        self._sync_panels_from_listwidget()
        # Optional: print debug confirmation in your preview box
        try:
            order = [self.panel_list.item(i).text() for i in range(self.panel_list.count())]
            self.preview.setPlainText(f"Reordered panels:\n" + "\n".join(order))
        except Exception:
            pass

