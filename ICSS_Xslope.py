# -*- coding: utf-8 -*-
# @Author: Ze Liu
# @Date: 2025-11-16
# @ProjectName: ICSS-Xslope
# @Description: A Rapid Slope Stability Assessment Method Based on Slope Size Parameters and the Slope Shape Influence Factor with GUI

import numpy as np
import pandas as pd
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QFont, QIcon, QColor, QLinearGradient
from PyQt5.QtWidgets import (QApplication, QMainWindow, QMessageBox, QLabel, 
                             QStatusBar, QWidget, QVBoxLayout, QHBoxLayout, 
                             QDoubleSpinBox, QPushButton, QFrame, QGroupBox,
                             QScrollArea)
import sys


# ============================================================================
# CALCULATION FUNCTIONS - DELTA FROM H
# ============================================================================

def get_file_and_sheet_name_h(alpha_w_val, r_u_val, h_star_val):
    if r_u_val == 0 and alpha_w_val == 0:
        file_name_val = ".\\para_files\\r_u=0,alpha_w=0.xlsx"
    elif r_u_val == 0 and alpha_w_val == 0.05:
        file_name_val = ".\\para_files\\alpha_w=0.05.xlsx"
    elif r_u_val == 0 and alpha_w_val == 0.10:
        file_name_val = ".\\para_files\\alpha_w=0.10.xlsx"
    elif r_u_val == 0.25 and alpha_w_val == 0:
        file_name_val = ".\\para_files\\r_u=0.25.xlsx"
    elif r_u_val == 0.50 and alpha_w_val == 0:
        file_name_val = ".\\para_files\\r_u=0.50.xlsx"
    else:
        raise ValueError("Parameters error in get_file_and_sheet_name_h function!")

    if h_star_val == 0.25:
        sheet_name_val = "H_star=0.25"
    elif h_star_val == 1:
        sheet_name_val = "H_star=1"
    elif h_star_val == 3:
        sheet_name_val = "H_star=3"
    elif h_star_val == 5:
        sheet_name_val = "H_star=5"
    elif h_star_val == 15:
        sheet_name_val = "H_star=15"
    elif h_star_val == 35:
        sheet_name_val = "H_star=35"
    elif h_star_val == 45:
        sheet_name_val = "H_star=45"
    else:
        raise ValueError("Parameters error in get_file_and_sheet_name_h function!")
    
    return file_name_val, sheet_name_val


def get_iloc_of_beta_h(h_val):
    h_current_val = [None, None]
    iloc_of_beta_val = [None, None]
    
    if 10 <= h_val < 40:
        iloc_of_beta_val[0] = int((h_val - 10) / 5) * 3
        h_current_val[0] = int(h_val / 5) * 5
        iloc_of_beta_val[1] = iloc_of_beta_val[0] + 3
        h_current_val[1] = int(h_val / 5) * 5 + 5
    elif h_val == 40:
        iloc_of_beta_val[0] = int((h_val - 10) / 5) * 3 - 3
        h_current_val[0] = 35
        iloc_of_beta_val[1] = iloc_of_beta_val[0] + 3
        h_current_val[1] = 40
    else:
        raise ValueError("Parameters error in get_iloc_of_beta_h function!")
    
    return iloc_of_beta_val, h_current_val


def get_delta_by_single_group_h(file_name_val, sheet_name_val, iloc_of_beta_val, beta_val):
    calc_data = pd.read_excel(file_name_val, sheet_name=sheet_name_val)
    beta_data = np.array(calc_data.iloc[:, iloc_of_beta_val])
    delta_data = np.array(calc_data.iloc[:, iloc_of_beta_val + 1])
    
    delta_val = None
    for idx in range(len(beta_data) - 1):
        if beta_val == 55:
            delta_val = delta_data[-1]
        if beta_data[idx+1] > beta_val >= beta_data[idx]:
            delta_val = ((delta_data[idx + 1] - delta_data[idx]) / 
                        (beta_data[idx + 1] - beta_data[idx]) * 
                        (beta_val - beta_data[idx]) + delta_data[idx])
            break
    
    return delta_val


def get_delta_by_h(alpha_w_val, r_u_val, h_star_val, h_val, beta_val):
    file_name_val, sheet_name_val = get_file_and_sheet_name_h(alpha_w_val, r_u_val, h_star_val)
    iloc_of_beta_val, h_current_val = get_iloc_of_beta_h(h_val)
    
    delta_1_val = get_delta_by_single_group_h(file_name_val, sheet_name_val, iloc_of_beta_val[0], beta_val)
    delta_2_val = get_delta_by_single_group_h(file_name_val, sheet_name_val, iloc_of_beta_val[1], beta_val)
    
    delta_val = ((delta_2_val - delta_1_val) / (h_current_val[1] - h_current_val[0]) * 
                (h_val - h_current_val[0]) + delta_1_val)
    
    return delta_val


# ============================================================================
# CALCULATION FUNCTIONS - DELTA FROM H_STAR
# ============================================================================

def get_delta_by_h_star(alpha_w_val, r_u_val, h_star_val, h_val, beta_val):
    h_star_current_val = [None, None]
    
    if 0.25 <= h_star_val < 1:
        h_star_current_val = [0.25, 1]
    elif 1 <= h_star_val < 3:
        h_star_current_val = [1, 3]
    elif 3 <= h_star_val < 5:
        h_star_current_val = [3, 5]
    elif 5 <= h_star_val < 15:
        h_star_current_val = [5, 15]
    elif 15 < h_star_val <= 35:
        h_star_current_val = [15, 35]
    elif 35 < h_star_val <= 45:
        h_star_current_val = [35, 45]
    else:
        raise ValueError("Parameters error in get_delta_by_h_star function!")

    delta_1_val = get_delta_by_h(alpha_w_val, r_u_val, h_star_current_val[0], h_val, beta_val)
    delta_2_val = get_delta_by_h(alpha_w_val, r_u_val, h_star_current_val[1], h_val, beta_val)
    
    delta_val = ((delta_2_val - delta_1_val) / (h_star_current_val[1] - h_star_current_val[0]) * 
                (h_star_val - h_star_current_val[0]) + delta_1_val)
    
    return delta_val


# ============================================================================
# CALCULATION FUNCTIONS - DELTA FROM R_U AND ALPHA_W
# ============================================================================

def get_delta_when_r_u_0(alpha_w_val, r_u_val, h_star_val, h_val, beta_val):
    if r_u_val != 0:
        raise ValueError("One of alpha_w and r_u must be 0!")

    if 0 <= alpha_w_val <= 0.05:
        alpha_w_current_val = [0.0, 0.05]
    elif 0.05 < alpha_w_val <= 0.10:
        alpha_w_current_val = [0.05, 0.10]
    else:
        raise ValueError("alpha_w not in 0 ~ 0.1!")

    delta_1_val = get_delta_by_h_star(alpha_w_current_val[0], r_u_val, h_star_val, h_val, beta_val)
    delta_2_val = get_delta_by_h_star(alpha_w_current_val[1], r_u_val, h_star_val, h_val, beta_val)

    delta_val = ((delta_2_val - delta_1_val) / (alpha_w_current_val[1] - alpha_w_current_val[0]) * 
                (alpha_w_val - alpha_w_current_val[0]) + delta_1_val)

    return delta_val


def get_delta_when_alpha_w_0(alpha_w_val, r_u_val, h_star_val, h_val, beta_val):
    if alpha_w_val != 0:
        raise ValueError("One of alpha_w and r_u must be 0!")

    if 0.0 <= r_u_val <= 0.25:
        r_u_current_val = [0.0, 0.25]
    elif 0.25 < r_u_val <= 0.50:
        r_u_current_val = [0.25, 0.50]
    else:
        raise ValueError("r_u not in 0 ~ 0.5!")

    delta_1_val = get_delta_by_h_star(alpha_w_val, r_u_current_val[0], h_star_val, h_val, beta_val)
    delta_2_val = get_delta_by_h_star(alpha_w_val, r_u_current_val[1], h_star_val, h_val, beta_val)

    delta_val = ((delta_2_val - delta_1_val) / (r_u_current_val[1] - r_u_current_val[0]) * 
                (r_u_val - r_u_current_val[0]) + delta_1_val)
    
    return delta_val


def get_delta_by_alpha_w_r_u(alpha_w_val, r_u_val, h_star_val, h_val, beta_val):
    if alpha_w_val == 0:
        delta_val = get_delta_when_alpha_w_0(alpha_w_val, r_u_val, h_star_val, h_val, beta_val)
    else:
        delta_val = get_delta_when_r_u_0(alpha_w_val, r_u_val, h_star_val, h_val, beta_val)

    return delta_val


def calc_delta_func(r_u_val, alpha_w_val, c_val, gamma_val, h_val, varphi_val, beta_val):
    varphi_rad_val = np.radians(varphi_val)
    h_star_val = c_val / (gamma_val * np.tan(varphi_rad_val))
    
    delta_val = get_delta_by_alpha_w_r_u(alpha_w_val, r_u_val, h_star_val, h_val, beta_val)
    return delta_val


# ============================================================================
# CALCULATION FUNCTIONS - F FACTOR
# ============================================================================

def get_f_x_y_func(r_u_val, alpha_w_val):
    data_read = ".\\para_files\\f_calc_paras.xlsx"

    if r_u_val == 0 and alpha_w_val == 0:
        judge_sheet_name = ["r_u=0, alpha_w=0"]
    elif alpha_w_val == 0:
        if 0 <= r_u_val <= 0.25:
            judge_sheet_name = ["r_u=0, alpha_w=0", "r_u=0.25"]
        elif 0.25 < r_u_val <= 0.50:
            judge_sheet_name = ["r_u=0.25", "r_u=0.50"]
        else:
            raise ValueError("Groundwater or seismic factor error!")
    elif r_u_val == 0:
        if 0 <= alpha_w_val <= 0.05:
            judge_sheet_name = ["r_u=0, alpha_w=0", "alpha_w=0.05"]
        elif 0.05 < alpha_w_val <= 0.10:
            judge_sheet_name = ["alpha_w=0.05", "alpha_w=0.10"]
        else:
            raise ValueError("Groundwater or seismic factor error!")
    else:
        raise ValueError("Groundwater or seismic factor error!")

    if len(judge_sheet_name) == 1:
        data = pd.read_excel(data_read, sheet_name=judge_sheet_name[0])
        f_x_val = np.array(data.iloc[:, 0])
        f_y_val = np.array(data.iloc[:, 1])
        return [[f_x_val], [f_y_val]]
    else:
        data_1 = pd.read_excel(data_read, sheet_name=judge_sheet_name[0])
        data_2 = pd.read_excel(data_read, sheet_name=judge_sheet_name[1])
        f_x_1 = np.array(data_1.iloc[:, 0])
        f_y_1 = np.array(data_1.iloc[:, 1])
        f_x_2 = np.array(data_2.iloc[:, 0])
        f_y_2 = np.array(data_2.iloc[:, 1])
        return [[f_x_1, f_x_2], [f_y_1, f_y_2]]


def get_f_func(f_x_val, f_y_val, x_c_val, y_c_val):
    def get_lines_func(x_arr, y_arr):
        x_i = x_arr[:-1]
        x_i_1 = x_arr[1:]
        y_i = y_arr[:-1]
        y_i_1 = y_arr[1:]
        k_arr = (y_i - y_i_1) / (x_i - x_i_1)
        b_arr = y_i - k_arr * x_i
        return k_arr, b_arr

    k_c = y_c_val / x_c_val
    b_c = 0
    
    k_i, b_i = get_lines_func(f_x_val, f_y_val)
    x_ji = (b_i - b_c) / (k_c - k_i)
    y_ji = k_c * x_ji

    x_j, y_j = 0, 0
    for idx in range(len(x_ji)):
        if f_x_val[idx] <= x_ji[idx] <= f_x_val[idx + 1]:
            x_j, y_j = x_ji[idx], y_ji[idx]

    f_c_val = y_c_val / y_j
    return f_c_val


def get_f_mean_func(f_x_val, f_y_val, x_c_val, y_c_val, r_u_val, alpha_w_val):
    if len(f_x_val) == 1:
        f_mean_val = get_f_func(f_x_val[0], f_y_val[0], x_c_val, y_c_val)
    else:
        f_mean_1 = get_f_func(f_x_val[0], f_y_val[0], x_c_val, y_c_val)
        f_mean_2 = get_f_func(f_x_val[1], f_y_val[1], x_c_val, y_c_val)
        
        if alpha_w_val == 0:
            if r_u_val <= 0.25:
                f_mean_val = ((r_u_val - 0.0) * (f_mean_2 - f_mean_1) / (0.25 - 0.0) + f_mean_1)
            else:
                f_mean_val = ((r_u_val - 0.25) * (f_mean_2 - f_mean_1) / (0.50 - 0.25) + f_mean_1)
        else:
            if alpha_w_val <= 0.05:
                f_mean_val = ((alpha_w_val - 0.0) * (f_mean_2 - f_mean_1) / (0.05 - 0.0) + f_mean_1)
            else:
                f_mean_val = ((alpha_w_val - 0.05) * (f_mean_2 - f_mean_1) / (0.10 - 0.05) + f_mean_1)
    
    return f_mean_val


def calc_f_func(r_u_val, alpha_w_val, c_val, gamma_val, varphi_val):
    varphi_rad_val = np.radians(varphi_val)
    x_c_val = c_val / (gamma_val * 25)
    y_c_val = np.tan(varphi_rad_val)

    f_x_val, f_y_val = get_f_x_y_func(r_u_val, alpha_w_val)
    f_mean_val = get_f_mean_func(f_x_val, f_y_val, x_c_val, y_c_val, r_u_val, alpha_w_val)
    
    return f_mean_val


# ============================================================================
# CALCULATION FUNCTIONS - SAFETY FACTOR
# ============================================================================

def calc_f_s_func(r_u_val, alpha_w_val, c_val, gamma_val, h_val, varphi_val, beta_val):
    f_val = calc_f_func(r_u_val, alpha_w_val, c_val, gamma_val, varphi_val)
    delta_val = calc_delta_func(r_u_val, alpha_w_val, c_val, gamma_val, h_val, varphi_val, beta_val)
    f_s_val = f_val * delta_val
    
    return f_val, delta_val, f_s_val


# ============================================================================
# PARAMETER VALIDATION
# ============================================================================

def check_paras_func(c_val, gamma_val, varphi_val, r_u_val, alpha_w_val):
    check_result = [True, True, True, True]

    if gamma_val == 0 or varphi_val == 0:
        check_result[2] = False
        return check_result

    h_star_check = c_val / (gamma_val * np.tan(np.radians(varphi_val)))
    
    if h_star_check < 0.25:
        check_result[0] = False
    if h_star_check > 45:
        check_result[1] = False
    if alpha_w_val != 0 and r_u_val != 0:
        check_result[3] = False

    return check_result


# ============================================================================
# PYQT5 GUI - MAIN WINDOW
# ============================================================================

class ModernSpinBox(QDoubleSpinBox):
    """Custom styled spinbox"""
    def __init__(self):
        super().__init__()
        self.setStyleSheet("""
            QDoubleSpinBox {
                background-color: #FFFFFF;
                border: 2px solid #E0E0E0;
                border-radius: 6px;
                padding: 6px;
                font-size: 11pt;
                selection-background-color: #007ACC;
                color: #1E1E1E;
            }
            QDoubleSpinBox:focus {
                border: 2px solid #0078D4;
                background-color: #FFFFFF;
            }
            QDoubleSpinBox::up-button {
                border-left: 1px solid #E0E0E0;
                background-color: #F5F5F5;
                width: 20px;
            }
            QDoubleSpinBox::down-button {
                border-left: 1px solid #E0E0E0;
                background-color: #F5F5F5;
                width: 20px;
            }
            QDoubleSpinBox::up-button:hover {
                background-color: #E8E8E8;
            }
            QDoubleSpinBox::down-button:hover {
                background-color: #E8E8E8;
            }
        """)


class ModernButton(QPushButton):
    """Custom styled button"""
    def __init__(self, text):
        super().__init__(text)
        self.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                           stop:0 #0078D4, stop:1 #005A9E);
                color: white;
                border: none;
                border-radius: 6px;
                padding: 12px;
                font-size: 12pt;
                font-weight: bold;
                min-height: 40px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                           stop:0 #1084E0, stop:1 #0066B2);
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                           stop:0 #004A7A, stop:1 #003D63);
            }
        """)


class ResultCard(QWidget):
    """Modern result display card"""
    def __init__(self, title, unit=""):
        super().__init__()
        self.init_ui(title, unit)
    
    def init_ui(self, title, unit):
        layout = QHBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        
        title_label = QLabel(title)
        title_font = QFont("Segoe UI", 10)
        title_label.setFont(title_font)
        title_label.setStyleSheet("color: #404040; padding: 8px;")
        
        self.value_label = QLabel("---")
        value_font = QFont("Segoe UI", 14)
        value_font.setBold(True)
        self.value_label.setFont(value_font)
        self.value_label.setStyleSheet("""
            background-color: #F3F3F3;
            color: #0078D4;
            padding: 12px;
            border-radius: 4px;
            min-width: 100px;
            qproperty-alignment: AlignCenter;
        """)
        
        layout.addWidget(title_label, 1)
        layout.addWidget(self.value_label, 0)
        self.setLayout(layout)
    
    def set_value(self, value):
        self.value_label.setText(f"{value:.4f}")


class ICSSXslopeMainWindow(QMainWindow):
    """Modern ICSS-Xslope Application Main Window"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("ICSS-Xslope - Advanced Slope Stability Analysis System")
        self.setGeometry(50, 50, 1200, 800)
        
        self.slope_height = 0
        self.slope_angle = 0
        self.cohesion = 0
        self.unit_weight = 0
        self.friction_angle = 0
        self.groundwater_coeff = 0
        self.seismic_coeff = 0
        
        self.factor_f = 0
        self.shape_delta = 0
        self.final_f_s = 0
        
        self.init_ui()
        self.apply_global_stylesheet()
    
    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        left_panel = self.create_input_panel()
        right_panel = self.create_result_panel()
        
        main_layout.addWidget(left_panel, 40)
        main_layout.addWidget(right_panel, 60)
        
        self.statusBar = QStatusBar()
        self.setStatusBar(self.statusBar)
        self.set_status_bar()
    
    def create_input_panel(self):
        panel = QWidget()
        panel.setStyleSheet("""
            QWidget {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                           stop:0 #1E3A5F, stop:1 #2D5A8C);
            }
        """)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)
        
        title_label = QLabel("ICSS-Xslope")
        title_font = QFont("Segoe UI", 20)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setStyleSheet("color: #FFFFFF; padding: 12px 0px;")
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        
        subtitle_label = QLabel("Advanced Slope Stability Analysis")
        subtitle_font = QFont("Segoe UI", 10)
        subtitle_label.setFont(subtitle_font)
        subtitle_label.setStyleSheet("color: #B0C4DE; padding: 0px 0px 16px 0px;")
        subtitle_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(subtitle_label)
        
        separator1 = self.create_separator()
        layout.addWidget(separator1)
        
        layout.addWidget(self.create_input_group())
        layout.addStretch()
        
        separator2 = self.create_separator()
        layout.addWidget(separator2)
        
        self.calc_button = ModernButton("ANALYZE SLOPE STABILITY")
        self.calc_button.clicked.connect(self.on_calculate)
        layout.addWidget(self.calc_button)
        
        panel.setLayout(layout)
        return panel
    
    def create_input_group(self):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea {
                background-color: transparent;
                border: none;
            }
            QScrollBar:vertical {
                background-color: #1E3A5F;
                width: 8px;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical {
                background-color: #0078D4;
                border-radius: 4px;
            }
        """)
        
        content_widget = QWidget()
        content_layout = QVBoxLayout()
        content_layout.setContentsMargins(0, 0, 12, 0)
        content_layout.setSpacing(12)
        
        params = [
            ("Slope Height (m)", "H", 10.0, 40.0, 2, "slope_height"),
            ("Slope Angle (°)", "β", 15.0, 55.0, 2, "slope_angle"),
            ("Cohesion (kPa)", "c", 0.0, 99999.0, 2, "cohesion"),
            ("Unit Weight (kN/m³)", "γ", 0.0, 99999.0, 2, "unit_weight"),
            ("Friction Angle (°)", "φ", 0.0, 89.0, 2, "friction_angle"),
            ("Groundwater Coefficient", "r_u", 0.0, 0.5, 3, "groundwater_coeff"),
            ("Seismic Coefficient", "α_w", 0.0, 0.1, 3, "seismic_coeff"),
        ]
        
        for label_text, symbol, min_val, max_val, decimals, attr_name in params:
            group = self.create_param_input(label_text, symbol, min_val, max_val, decimals, attr_name)
            content_layout.addWidget(group)
        
        content_widget.setLayout(content_layout)
        scroll.setWidget(content_widget)
        return scroll
    
    def create_param_input(self, label_text, symbol, min_val, max_val, decimals, attr_name):
        group = QGroupBox()
        group.setStyleSheet("""
            QGroupBox {
                color: #FFFFFF;
                border: 1px solid #405A7F;
                border-radius: 4px;
                margin-top: 6px;
                padding-top: 6px;
                font-size: 9pt;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 3px 0 3px;
            }
        """)
        group.setTitle(label_text)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(6)
        
        spinbox = ModernSpinBox()
        spinbox.setRange(min_val, max_val)
        spinbox.setDecimals(decimals)
        if decimals == 2:
            spinbox.setSingleStep(1.0)
        else:
            spinbox.setSingleStep(0.05)
        
        setattr(self, f"{attr_name}_spinbox", spinbox)
        layout.addWidget(spinbox)
        
        group.setLayout(layout)
        return group
    
    def create_result_panel(self):
        panel = QWidget()
        panel.setStyleSheet("""
            QWidget {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                           stop:0 #F5F5F5, stop:1 #ECECEC);
            }
        """)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(24)
        
        title_label = QLabel("Analysis Results")
        title_font = QFont("Segoe UI", 18)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setStyleSheet("color: #1E1E1E; padding: 0px 0px 8px 0px;")
        layout.addWidget(title_label)
        
        desc_label = QLabel("Real-time calculation of slope stability factors")
        desc_font = QFont("Segoe UI", 9)
        desc_label.setFont(desc_font)
        desc_label.setStyleSheet("color: #606060; padding: 0px 0px 16px 0px;")
        layout.addWidget(desc_label)
        
        self.result_cards = {}
        
        results = [
            ("Standard Shape Safety Factor", "f"),
            ("Slope Shape Influence Factor", "δ"),
            ("Final Safety Factor", "F_s"),
        ]
        
        for title, key in results:
            card = ResultCard(title)
            self.result_cards[key] = card
            layout.addWidget(card)
        
        layout.addStretch()
        
        info_box = QWidget()
        info_layout = QVBoxLayout()
        info_layout.setContentsMargins(16, 16, 16, 16)
        
        info_text = QLabel(
            "ICSS-Xslope uses advanced interpolation methods to calculate\n"
            "slope stability factors based on geological and geometric parameters."
        )
        info_text.setFont(QFont("Segoe UI", 9))
        info_text.setStyleSheet("color: #606060; line-height: 1.5;")
        info_text.setWordWrap(True)
        info_layout.addWidget(info_text)
        
        info_box.setStyleSheet("""
            QWidget {
                background-color: #E8F0F8;
                border-radius: 6px;
                border-left: 4px solid #0078D4;
            }
        """)
        info_box.setLayout(info_layout)
        layout.addWidget(info_box)
        
        panel.setLayout(layout)
        return panel
    
    def create_separator(self):
        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setStyleSheet("background-color: #405A7F; height: 1px; border: none;")
        return separator
    
    def on_calculate(self):
        self.get_parameters()
        
        if self.check_parameters():
            return
        
        try:
            self.factor_f, self.shape_delta, self.final_f_s = calc_f_s_func(
                self.groundwater_coeff, self.seismic_coeff, self.cohesion,
                self.unit_weight, self.slope_height, self.friction_angle, self.slope_angle
            )
            
            self.display_results()
            QMessageBox.information(self, "Success", 
                                   "Slope stability analysis completed successfully!")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Calculation failed:\n{str(e)}")
    
    def get_parameters(self):
        self.slope_height = self.slope_height_spinbox.value()
        self.slope_angle = self.slope_angle_spinbox.value()
        self.cohesion = self.cohesion_spinbox.value()
        self.unit_weight = self.unit_weight_spinbox.value()
        self.friction_angle = self.friction_angle_spinbox.value()
        self.groundwater_coeff = self.groundwater_coeff_spinbox.value()
        self.seismic_coeff = self.seismic_coeff_spinbox.value()
    
    def check_parameters(self):
        check_result = check_paras_func(
            self.cohesion, self.unit_weight, self.friction_angle,
            self.groundwater_coeff, self.seismic_coeff
        )
        
        messages = {
            2: "Unit weight (γ) and friction angle (φ) cannot be zero!",
            1: "Equivalent height exceeds 45m. Reduce cohesion or increase γ/φ.",
            0: "Equivalent height below 0.25m. Increase cohesion or reduce γ/φ.",
            3: "Only one of groundwater coefficient and seismic coefficient can be non-zero!"
        }
        
        for idx, msg in messages.items():
            if not check_result[idx]:
                QMessageBox.warning(self, "Parameter Validation Error", msg)
                return True
        
        return False
    
    def display_results(self):
        self.result_cards['f'].set_value(self.factor_f)
        self.result_cards['δ'].set_value(self.shape_delta)
        self.result_cards['F_s'].set_value(self.final_f_s)
    
    def set_status_bar(self):
        status_label = QLabel(
            "ICSS-Xslope | Author: Ze Liu | Date: 2025-11-16 | "
            "Research Center of Deep Rock Engineering"
        )
        status_label.setStyleSheet("color: #FFFFFF; padding: 6px 12px;")
        self.statusBar.addWidget(status_label, 1)
        self.statusBar.setStyleSheet("""
            QStatusBar {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                           stop:0 #1E3A5F, stop:1 #2D5A8C);
                border-top: 1px solid #0078D4;
                color: #FFFFFF;
            }
        """)
    
    def apply_global_stylesheet(self):
        self.setStyleSheet("""
            QMainWindow {
                background-color: #FFFFFF;
            }
            QLabel {
                color: #1E1E1E;
            }
            QMessageBox QLabel {
                color: #1E1E1E;
            }
            QMessageBox QPushButton {
                min-width: 60px;
            }
        """)


# ============================================================================
# APPLICATION ENTRY POINT
# ============================================================================

def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    window = ICSSXslopeMainWindow()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()