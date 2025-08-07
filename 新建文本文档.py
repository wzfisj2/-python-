import tkinter as tk
from tkinter import messagebox
import sympy as sp
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk

# --- 数学引擎核心 (使用 SymPy) ---
def perform_calculation(expression_str, calculation_type):
    """
    执行数学计算
    :param expression_str: 用户输入的数学表达式字符串
    :param calculation_type: 计算类型 ('solve', 'diff', 'integrate')
    :return: 计算结果的字符串形式或SymPy对象
    """
    try:
        x = sp.symbols('x')
        expr = sp.sympify(expression_str)

        if calculation_type == 'solve':
            solutions = sp.solve(expr, x)
            return f"X轴交点 (Roots): {solutions}"
        elif calculation_type == 'differentiate':
            derivative = sp.diff(expr, x)
            return f"导数 (Derivative): {derivative}"
        elif calculation_type == 'integrate':
            integral = sp.integrate(expr, x)
            return f"不定积分 (Integral): {integral}"
        elif calculation_type == 'get_roots':
            # 返回数值解
            return sp.solve(expr, x)
        elif calculation_type == 'get_y_intercept':
            # 返回y轴交点
            return expr.subs(x, 0)
        else:
            return "错误: 无效的计算类型"
    except (sp.SympifyError, TypeError, ValueError) as e:
        return f"表达式错误: {e}"

# --- GUI 应用 ---
class MathApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Python 数学工具")
        self.root.geometry("800x650")

        # --- 框架 ---
        control_frame = tk.Frame(root, padx=10, pady=10)
        control_frame.pack(side=tk.TOP, fill=tk.X)

        plot_frame = tk.Frame(root)
        plot_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # --- 输入控件 ---
        tk.Label(control_frame, text="输入表达式 f(x):").pack(side=tk.LEFT)
        self.expr_entry = tk.Entry(control_frame, width=30, font=('Arial', 12))
        self.expr_entry.pack(side=tk.LEFT, padx=5, expand=True, fill=tk.X)
        self.expr_entry.insert(0, "x**2 - 4")

        # --- 按钮 ---
        solve_btn = tk.Button(control_frame, text="求解", command=self.solve_expr)
        solve_btn.pack(side=tk.LEFT, padx=2)

        diff_btn = tk.Button(control_frame, text="求导", command=self.differentiate_expr)
        diff_btn.pack(side=tk.LEFT, padx=2)

        integrate_btn = tk.Button(control_frame, text="积分", command=self.integrate_expr)
        integrate_btn.pack(side=tk.LEFT, padx=2)
        
        plot_btn = tk.Button(control_frame, text="绘图", command=self.plot_expr, bg="#4CAF50", fg="white")
        plot_btn.pack(side=tk.LEFT, padx=2)

        # --- 绘图区 ---
        self.figure = plt.Figure(figsize=(5, 4), dpi=100)
        self.ax = self.figure.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.figure, master=plot_frame)
        self.canvas_widget = self.canvas.get_tk_widget()
        self.canvas_widget.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # 添加 Matplotlib 的导航工具栏
        toolbar = NavigationToolbar2Tk(self.canvas, plot_frame)
        toolbar.update()
        self.canvas_widget.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # --- 悬停提示 ---
        self.annot = self.ax.annotate("", xy=(0,0), xytext=(15,15),
            textcoords="offset points",
            bbox=dict(boxstyle="round,pad=0.5", fc="yellow", alpha=0.7),
            arrowprops=dict(arrowstyle="->"))
        self.annot.set_visible(False)
        self.intersection_points = [] # 存储交点

        self.canvas.mpl_connect("motion_notify_event", self.hover)
        
        # 初始绘图
        self.plot_expr()


    def _get_expression(self):
        expr_str = self.expr_entry.get()
        if not expr_str:
            messagebox.showerror("错误", "表达式不能为空！")
            return None
        return expr_str

    def solve_expr(self):
        expr_str = self._get_expression()
        if expr_str:
            result = perform_calculation(expr_str, 'solve')
            messagebox.showinfo("求解结果", result)

    def differentiate_expr(self):
        expr_str = self._get_expression()
        if expr_str:
            result = perform_calculation(expr_str, 'differentiate')
            messagebox.showinfo("求导结果", result)

    def integrate_expr(self):
        expr_str = self._get_expression()
        if expr_str:
            result = perform_calculation(expr_str, 'integrate')
            messagebox.showinfo("积分结果", result)

    def plot_expr(self):
        expr_str = self._get_expression()
        if not expr_str:
            return

        self.ax.clear()
        self.intersection_points.clear() # 清空旧的交点

        try:
            x_sym = sp.symbols('x')
            expr = sp.sympify(expr_str)
            func = sp.lambdify(x_sym, expr, 'numpy')

            x_vals = np.linspace(-10, 10, 400)
            y_vals = func(x_vals)
            y_vals[np.isinf(y_vals)] = np.nan

            self.ax.plot(x_vals, y_vals, label=f'f(x) = {expr_str}')

            # --- 计算并绘制交点 ---
            # Y轴交点
            try:
                y_intercept = float(expr.subs(x_sym, 0))
                self.intersection_points.append((0, y_intercept))
            except (TypeError, ValueError):
                pass # 如果交点是复数或无法计算，则忽略

            # X轴交点
            try:
                roots = sp.solve(expr, x_sym)
                for root in roots:
                    if root.is_real: # 只处理实数根
                        self.intersection_points.append((float(root), 0))
            except Exception:
                pass # 如果求解失败，则忽略

            # 绘制交点
            if self.intersection_points:
                xs, ys = zip(*self.intersection_points)
                self.ax.scatter(xs, ys, color='red', zorder=5) # zorder确保点在最上层

            self.ax.set_title("函数图像 (可拖动和缩放)")
            self.ax.set_xlabel("x")
            self.ax.set_ylabel("f(x)")
            self.ax.grid(True)
            self.ax.axhline(0, color='black', linewidth=0.5)
            self.ax.axvline(0, color='black', linewidth=0.5)
            self.ax.legend()
            self.canvas.draw()

        except Exception as e:
            messagebox.showerror("绘图错误", f"无法绘制表达式: {e}")

    def update_annot(self, point):
        """更新悬停注释的内容和位置"""
        x, y = point
        self.annot.xy = (x, y)
        self.annot.set_text(f"({x:.2f}, {y:.2f})") # 格式化坐标显示
        self.annot.get_bbox_patch().set_alpha(0.7)

    def hover(self, event):
        """鼠标悬停事件处理"""
        vis = self.annot.get_visible()
        if event.inaxes == self.ax:
            # 检查是否悬停在某个交点上
            for point in self.intersection_points:
                # 计算鼠标位置与点的显示坐标距离
                cont, _ = self.ax.transData.transform(point), (event.x, event.y)
                distance = np.sqrt((cont[0] - event.x)**2 + (cont[1] - event.y)**2)

                if distance < 10: # 如果距离小于10个像素点
                    self.update_annot(point)
                    self.annot.set_visible(True)
                    self.canvas.draw_idle()
                    return
        
        # 如果没有悬停在任何点上，则隐藏注释
        if vis:
            self.annot.set_visible(False)
            self.canvas.draw_idle()


if __name__ == "__main__":
    root = tk.Tk()
    app = MathApp(root)
    root.mainloop()
