# data_viz_app/gui/controls_panel.py
from PyQt5.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QLabel, QComboBox,
    QLineEdit, QFileDialog, QTextEdit, QListWidget, QSpinBox, QDialog,
    QColorDialog, QFormLayout, QMessageBox, QListWidgetItem, QHBoxLayout as QH,
    QCheckBox
)
from PyQt5.QtCore import Qt
import pandas as pd
import uuid, os, json

from core import data_loader, config_manager, export_manager, chart_generator

# Templates directory (inside project)
TEMPLATE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'templates')
if not os.path.exists(TEMPLATE_DIR):
    os.makedirs(TEMPLATE_DIR, exist_ok=True)


def _make_display_text(panel):
    """Readable text for QListWidget entries."""
    sec = ''
    if panel.get('secondary_y'):
        sec = f" | sec:{panel.get('secondary_y')}({panel.get('secondary_kind','')})"
    return f"{panel['type'].upper()} | X:{panel.get('x','')} Y:{panel.get('y','')} Title:{panel.get('title','')}{sec}"


class PanelDialog(QDialog):
    """
    Rich dialog for adding/editing a panel.
    X/Y are QComboBox populated by df_columns. Supports optional secondary Y-axis.
    """
    def __init__(self, parent=None, panel=None, df_columns=None):
        super().__init__(parent)
        self.setWindowTitle('Panel Editor')
        self.setModal(True)
        self.panel = panel or {}
        self.df_columns = df_columns or []

        self.layout = QVBoxLayout(self)
        form = QFormLayout()

        # Chart type
        self.type_cb = QComboBox()
        self.type_cb.addItems(['bar', 'line', 'histogram', 'pie'])
        form.addRow(QLabel('Chart Type:'), self.type_cb)

        # X and Y column selectors (dropdowns populated from df_columns)
        self.x_cb = QComboBox()
        self.y_cb = QComboBox()
        # make editable so user may type column name if needed
        self.x_cb.setEditable(True)
        self.y_cb.setEditable(True)
        # populate
        self.x_cb.addItems(self.df_columns)
        self.y_cb.addItems(self.df_columns)
        form.addRow(QLabel('X column:'), self.x_cb)
        form.addRow(QLabel('Y column (not required for histogram):'), self.y_cb)

        # Title
        self.title_input = QLineEdit(self.panel.get('title', ''))
        form.addRow(QLabel('Title:'), self.title_input)

        # Color chooser
        self.color_btn = QPushButton('Choose Color')
        self.color_display = QLineEdit(self.panel.get('color', ''))
        self.color_display.setReadOnly(True)
        color_h = QH()
        color_h.addWidget(self.color_btn)
        color_h.addWidget(self.color_display)
        form.addRow(QLabel('Color:'), color_h)
        self.color_btn.clicked.connect(self.choose_color)

        # style dropdown (seaborn styles)
        self.style_cb = QComboBox()
        self.style_cb.addItems(['whitegrid', 'darkgrid', 'white', 'ticks', 'dark'])
        self.style_cb.setCurrentText(self.panel.get('style', 'whitegrid'))
        form.addRow(QLabel('Style:'), self.style_cb)

        # Secondary axis controls
        self.sec_checkbox = QCheckBox('Enable secondary Y-axis (right)')
        form.addRow(self.sec_checkbox)

        self.sec_y_cb = QComboBox()
        self.sec_y_cb.setEditable(True)
        self.sec_y_cb.addItems(self.df_columns)
        form.addRow(QLabel('Secondary Y column:'), self.sec_y_cb)

        self.sec_kind_cb = QComboBox()
        self.sec_kind_cb.addItems(['line', 'bar'])
        form.addRow(QLabel('Secondary plot type:'), self.sec_kind_cb)

        self.sec_color_btn = QPushButton('Choose Secondary Color')
        self.sec_color_display = QLineEdit(self.panel.get('secondary_color', ''))
        self.sec_color_display.setReadOnly(True)
        sec_color_h = QH()
        sec_color_h.addWidget(self.sec_color_btn)
        sec_color_h.addWidget(self.sec_color_display)
        form.addRow(QLabel('Secondary color:'), sec_color_h)
        self.sec_color_btn.clicked.connect(self.choose_secondary_color)

        # axis limits
        self.xmin = QLineEdit(self.panel.get('xlim_min', ''))
        self.xmax = QLineEdit(self.panel.get('xlim_max', ''))
        self.ymin = QLineEdit(self.panel.get('ylim_min', ''))
        self.ymax = QLineEdit(self.panel.get('ylim_max', ''))
        form.addRow(QLabel('Xmin:'), self.xmin)
        form.addRow(QLabel('Xmax:'), self.xmax)
        form.addRow(QLabel('Ymin:'), self.ymin)
        form.addRow(QLabel('Ymax:'), self.ymax)

        # secondary limits (optional)
        self.sec_ymin = QLineEdit(self.panel.get('secondary_ylim_min', ''))
        self.sec_ymax = QLineEdit(self.panel.get('secondary_ylim_max', ''))
        form.addRow(QLabel('Secondary Ymin:'), self.sec_ymin)
        form.addRow(QLabel('Secondary Ymax:'), self.sec_ymax)

        self.layout.addLayout(form)

        # buttons
        btn_h = QHBoxLayout()
        self.ok = QPushButton('OK')
        self.cancel = QPushButton('Cancel')
        btn_h.addWidget(self.ok)
        btn_h.addWidget(self.cancel)
        self.layout.addLayout(btn_h)

        self.ok.clicked.connect(self.accept)
        self.cancel.clicked.connect(self.reject)

        # pre-fill when editing
        if panel:
            self.type_cb.setCurrentText(panel.get('type', 'bar'))
            if panel.get('x') is not None:
                # if panel x not in columns, show it anyway (editable combobox)
                if panel.get('x') not in self.df_columns:
                    self.x_cb.addItem(panel.get('x'))
                self.x_cb.setCurrentText(panel.get('x', ''))
            if panel.get('y') is not None:
                if panel.get('y') not in self.df_columns:
                    self.y_cb.addItem(panel.get('y'))
                self.y_cb.setCurrentText(panel.get('y', ''))
            self.title_input.setText(panel.get('title', ''))
            self.color_display.setText(panel.get('color', ''))
            self.style_cb.setCurrentText(panel.get('style', 'whitegrid'))
            self.xmin.setText(str(panel.get('xlim_min', '')))
            self.xmax.setText(str(panel.get('xlim_max', '')))
            self.ymin.setText(str(panel.get('ylim_min', '')))
            self.ymax.setText(str(panel.get('ylim_max', '')))

            # secondary prefill
            if panel.get('secondary_y'):
                self.sec_checkbox.setChecked(True)
                if panel.get('secondary_y') not in self.df_columns:
                    self.sec_y_cb.addItem(panel.get('secondary_y'))
                self.sec_y_cb.setCurrentText(panel.get('secondary_y'))
                self.sec_kind_cb.setCurrentText(panel.get('secondary_kind', 'line'))
                self.sec_color_display.setText(panel.get('secondary_color', ''))
                self.sec_ymin.setText(str(panel.get('secondary_ylim_min', '')))
                self.sec_ymax.setText(str(panel.get('secondary_ylim_max', '')))

    def choose_color(self):
        col = QColorDialog.getColor()
        if col.isValid():
            self.color_display.setText(col.name())

    def choose_secondary_color(self):
        col = QColorDialog.getColor()
        if col.isValid():
            self.sec_color_display.setText(col.name())

    def get_panel(self):
        """Collect user inputs and return a panel dict (limits parsed to floats or None)."""
        p = {
            'type': self.type_cb.currentText(),
            'x': self.x_cb.currentText().strip(),
            'y': self.y_cb.currentText().strip(),
            'title': self.title_input.text().strip(),
            'color': self.color_display.text().strip(),
            'style': self.style_cb.currentText(),
        }
        # secondary fields
        if self.sec_checkbox.isChecked():
            p['secondary_y'] = self.sec_y_cb.currentText().strip()
            p['secondary_kind'] = self.sec_kind_cb.currentText()
            p['secondary_color'] = self.sec_color_display.text().strip()
        else:
            p['secondary_y'] = None
            p['secondary_kind'] = None
            p['secondary_color'] = None

        # parse numeric limits
        try:
            p['xlim_min'] = float(self.xmin.text()) if self.xmin.text() != '' else None
        except ValueError:
            p['xlim_min'] = None
        try:
            p['xlim_max'] = float(self.xmax.text()) if self.xmax.text() != '' else None
        except ValueError:
            p['xlim_max'] = None
        try:
            p['ylim_min'] = float(self.ymin.text()) if self.ymin.text() != '' else None
        except ValueError:
            p['ylim_min'] = None
        try:
            p['ylim_max'] = float(self.ymax.text()) if self.ymax.text() != '' else None
        except ValueError:
            p['ylim_max'] = None

        # secondary limits parsing
        try:
            p['secondary_ylim_min'] = float(self.sec_ymin.text()) if self.sec_ymin.text() != '' else None
        except ValueError:
            p['secondary_ylim_min'] = None
        try:
            p['secondary_ylim_max'] = float(self.sec_ymax.text()) if self.sec_ymax.text() != '' else None
        except ValueError:
            p['secondary_ylim_max'] = None

        return p


class ControlsPanel(QWidget):
    """Main controls panel on the left side of the app."""
    def __init__(self, chart_view, parent=None):
        super().__init__(parent)
        self.chart_view = chart_view
        self.df = pd.DataFrame()
        self.columns = []          # list of column names from loaded df
        self.panels = []           # ordered list of panel dicts
        self.panel_map = {}        # id -> panel dict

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

        # Layout controls (rows x cols)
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
        panel_header = QLabel('Panels (drag to reorder):')
        main_layout.addWidget(panel_header)

        pnl_layout = QHBoxLayout()
        self.panel_list = QListWidget()
        # enable drag-drop reordering
        self.panel_list.setDragDropMode(QListWidget.InternalMove)
        self.panel_list.setDefaultDropAction(Qt.MoveAction)
        # connect rowsMoved to sync internal order
        try:
            self.panel_list.model().rowsMoved.connect(self.on_panels_reordered)
        except Exception:
            pass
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

        # Plot & export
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
                self.columns = list(self.df.columns)
                self.preview.setPlainText(self.df.head(10).to_string())
                # Optionally show available columns for debugging
                # self.preview.append('\nColumns:\n' + ', '.join(self.columns))
            except Exception as e:
                self.preview.setPlainText(f'Error loading file: {e}')

    def add_panel_dialog(self):
        dlg = PanelDialog(self, df_columns=self.columns)
        if dlg.exec_():
            panel = dlg.get_panel()
            # validation (ensures columns exist if df loaded)
            if not self._validate_panel_columns(panel):
                return
            panel_id = str(uuid.uuid4())
            panel['id'] = panel_id
            # construct xlim/ylim tuples if provided
            panel['xlim'] = (panel.pop('xlim_min'), panel.pop('xlim_max')) if panel.get('xlim_min') is not None or panel.get('xlim_max') is not None else None
            panel['ylim'] = (panel.pop('ylim_min'), panel.pop('ylim_max')) if panel.get('ylim_min') is not None or panel.get('ylim_max') is not None else None
            # secondary ylim tuple
            if panel.get('secondary_ylim_min') is not None or panel.get('secondary_ylim_max') is not None:
                panel['secondary_ylim'] = (panel.pop('secondary_ylim_min'), panel.pop('secondary_ylim_max'))
            else:
                panel['secondary_ylim'] = None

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
        dlg = PanelDialog(self, panel=panel, df_columns=self.columns)
        if dlg.exec_():
            new_panel = dlg.get_panel()
            if not self._validate_panel_columns(new_panel):
                return
            new_panel['id'] = pid
            new_panel['xlim'] = (new_panel.pop('xlim_min'), new_panel.pop('xlim_max')) if new_panel.get('xlim_min') is not None or new_panel.get('xlim_max') is not None else None
            new_panel['ylim'] = (new_panel.pop('ylim_min'), new_panel.pop('ylim_max')) if new_panel.get('ylim_min') is not None or new_panel.get('ylim_max') is not None else None
            if new_panel.get('secondary_ylim_min') is not None or new_panel.get('secondary_ylim_max') is not None:
                new_panel['secondary_ylim'] = (new_panel.pop('secondary_ylim_min'), new_panel.pop('secondary_ylim_max'))
            else:
                new_panel['secondary_ylim'] = None
            self.panel_map[pid] = new_panel
            # also update panels list in-place
            for i, p in enumerate(self.panels):
                if p.get('id') == pid:
                    self.panels[i] = new_panel
                    break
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
        """Ensure chosen columns exist if a dataframe has been loaded; histograms only need X."""
        cols = list(self.df.columns) if hasattr(self.df, 'columns') else []
        ctype = panel.get('type')
        x = panel.get('x')
        y = panel.get('y')
        # Only validate when df loaded (columns list not empty)
        if cols:
            if ctype in ['bar', 'line', 'pie']:
                if not x or x not in cols:
                    QMessageBox.warning(self, 'Validation Error', f"X column '{x}' not found in dataset.")
                    return False
                if not y or y not in cols:
                    QMessageBox.warning(self, 'Validation Error', f"Y column '{y}' not found in dataset.")
                    return False
            elif ctype == 'histogram':
                if not x or x not in cols:
                    QMessageBox.warning(self, 'Validation Error', f"Column '{x}' not found for histogram.")
                    return False
            # validate secondary if set
            sec = panel.get('secondary_y')
            if sec:
                if sec not in cols:
                    QMessageBox.warning(self, 'Validation Error', f"Secondary column '{sec}' not found in dataset.")
                    return False
        return True

    def _sync_panels_from_listwidget(self):
        """Rebuild self.panels according to the current QListWidget order (uses stored ids)."""
        new_panels = []
        for i in range(self.panel_list.count()):
            item = self.panel_list.item(i)
            pid = item.data(Qt.UserRole)
            if pid in self.panel_map:
                new_panels.append(self.panel_map[pid])
        self.panels = new_panels

    def on_panels_reordered(self, parent, start, end, destination, row):
        """Handler called after drag-and-drop reorder in the QListWidget."""
        # synchronize internal panels order with the visual order
        self._sync_panels_from_listwidget()
        # optional feedback
        try:
            order = [self.panel_list.item(i).text() for i in range(self.panel_list.count())]
            self.preview.setPlainText("Reordered panels:\n" + "\n".join(order))
        except Exception:
            pass

    def plot_multi(self):
        if not hasattr(self, 'df') or self.df is None or self.df.empty:
            self.preview.setPlainText('Load a dataset first.')
            return
        # update internal order to match listwidget (in case user dragged)
        self._sync_panels_from_listwidget()
        count = len(self.panels)
        if count == 0:
            self.preview.setPlainText('Add at least one panel.')
            return
        rows = self.rows_spin.value()
        cols = self.cols_spin.value()
        # auto-resize layout if needed (expand rows)
        if count > rows * cols:
            cols = max(1, cols)
            rows = -(-count // cols)  # ceil division
            self.rows_spin.setValue(rows)

        panels_to_plot = []
        for p in self.panels:
            plot_func, kwargs = self._resolve_plot_function_and_kwargs(p)
            # inject color, style, limits
            if p.get('color'):
                kwargs['color'] = p.get('color')
            if p.get('style'):
                kwargs['style'] = p.get('style')
            if p.get('xlim'):
                kwargs['xlim'] = p.get('xlim')
            if p.get('ylim'):
                kwargs['ylim'] = p.get('ylim')
            # inject secondary args if present
            if p.get('secondary_y'):
                kwargs['secondary_y'] = p.get('secondary_y')
                kwargs['secondary_kind'] = p.get('secondary_kind')
                kwargs['secondary_color'] = p.get('secondary_color')
                kwargs['secondary_ylim'] = p.get('secondary_ylim')
            panels_to_plot.append({'plot_func': plot_func, 'kwargs': kwargs})

        try:
            self.chart_view.render_multi(panels_to_plot, self.df, nrows=rows, ncols=cols)
        except Exception as e:
            self.preview.setPlainText(f'Error plotting multi: {e}')

    def _resolve_plot_function_and_kwargs(self, panel):
        """Map a panel dict to the chart_generator function and argument names."""
        ctype = panel.get('type')
        x = panel.get('x', '')
        y = panel.get('y', '')
        title = panel.get('title', '')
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
        """
        Export the current Matplotlib figure to disk.
        Adds TIFF and JPEG in the file dialog and appends extension if missing.
        """
        # include filter selection so we can detect user's chosen format
        filters = (
            'PNG Files (*.png);;PDF Files (*.pdf);;TIFF Files (*.tif *.tiff);;'
            'JPEG Files (*.jpg *.jpeg)'
        )
        path, selected_filter = QFileDialog.getSaveFileName(self, 'Save Figure', '', filters)
        if not path:
            return

        # If user omitted extension, append one based on the selected filter
        _, ext = os.path.splitext(path)
        if not ext:
            sel = (selected_filter or '').lower()
            if 'png' in sel:
                path += '.png'
            elif 'pdf' in sel:
                path += '.pdf'
            elif 'tiff' in sel or 'tif' in sel:
                path += '.tiff'
            elif 'jpeg' in sel or 'jpg' in sel:
                path += '.jpg'
            else:
                # default to PNG
                path += '.png'

        try:
            fig = self.chart_view.figure
            export_manager.export_figure(fig, path)
            self.preview.setPlainText(f'Figure exported to: {path}')
        except Exception as e:
            # Show helpful error in preview area
            self.preview.setPlainText(f'Error exporting: {e}')

    def save_config(self):
        path, _ = QFileDialog.getSaveFileName(self, 'Save Config', '', 'JSON Files (*.json)')
        if path:
            cfg = {
                'panels': [
                    {
                        'type': p['type'], 'x': p.get('x', ''), 'y': p.get('y', ''),
                        'title': p.get('title', ''), 'color': p.get('color', ''),
                        'style': p.get('style', ''), 'xlim': p.get('xlim'), 'ylim': p.get('ylim'),
                        'secondary_y': p.get('secondary_y'), 'secondary_kind': p.get('secondary_kind'),
                        'secondary_color': p.get('secondary_color'), 'secondary_ylim': p.get('secondary_ylim')
                    } for p in self.panels
                ],
                'rows': self.rows_spin.value(), 'cols': self.cols_spin.value()
            }
            try:
                config_manager.save_config(path, cfg)
                self.preview.setPlainText(f'Config saved to {path}')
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
                    # ensure xlim/ylim keys if present
                    if p.get('xlim'):
                        p['xlim_min'] = p['xlim'][0] if p['xlim'] else None
                        p['xlim_max'] = p['xlim'][1] if p['xlim'] else None
                    if p.get('ylim'):
                        p['ylim_min'] = p['ylim'][0] if p['ylim'] else None
                        p['ylim_max'] = p['ylim'][1] if p['ylim'] else None
                    # secondary ylim
                    if p.get('secondary_ylim'):
                        p['secondary_ylim_min'] = p['secondary_ylim'][0] if p['secondary_ylim'] else None
                        p['secondary_ylim_max'] = p['secondary_ylim'][1] if p['secondary_ylim'] else None
                    else:
                        p['secondary_ylim_min'] = None
                        p['secondary_ylim_max'] = None
                    self.panel_map[pid] = p
                    self.panels.append(p)
                    item = QListWidgetItem(_make_display_text(p))
                    item.setData(Qt.UserRole, pid)
                    self.panel_list.addItem(item)
                self.rows_spin.setValue(cfg.get('rows', 1))
                self.cols_spin.setValue(cfg.get('cols', 1))
                self.preview.setPlainText('Config loaded. Click Plot Multi to render.')
            except Exception as e:
                self.preview.setPlainText(f'Error loading config: {e}')

    def save_template(self):
        name, _ = QFileDialog.getSaveFileName(self, 'Save Template As', TEMPLATE_DIR, 'JSON Files (*.json)')
        if name:
            try:
                tpl = {'panels': [
                    {
                        'type': p['type'], 'x': p.get('x', ''), 'y': p.get('y', ''),
                        'title': p.get('title', ''), 'color': p.get('color', ''),
                        'style': p.get('style', ''), 'xlim': p.get('xlim'), 'ylim': p.get('ylim'),
                        'secondary_y': p.get('secondary_y'), 'secondary_kind': p.get('secondary_kind'),
                        'secondary_color': p.get('secondary_color'), 'secondary_ylim': p.get('secondary_ylim')
                    } for p in self.panels
                ]}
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
                    # ensure secondary_ylim unpack if present (keep keys consistent)
                    if p.get('secondary_ylim'):
                        p['secondary_ylim_min'] = p['secondary_ylim'][0] if p['secondary_ylim'] else None
                        p['secondary_ylim_max'] = p['secondary_ylim'][1] if p['secondary_ylim'] else None
                    else:
                        p['secondary_ylim_min'] = None
                        p['secondary_ylim_max'] = None
                    self.panel_map[pid] = p
                    self.panels.append(p)
                    item = QListWidgetItem(_make_display_text(p))
                    item.setData(Qt.UserRole, pid)
                    self.panel_list.addItem(item)
                self.preview.setPlainText(f'Template loaded from {path}')
            except Exception as e:
                self.preview.setPlainText(f'Error loading template: {e}')
