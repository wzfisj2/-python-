import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import tkinter.simpledialog
import sympy as sp
from sympy import Symbol
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
import matplotlib.pyplot as plt
import numpy as np

transformations = (standard_transformations + (implicit_multiplication_application,))

class MiniMathApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Mini Microsoft Math - Python")
        self.geometry("1000x680")
        self._build_ui()

    def _build_ui(self):
        top = ttk.Frame(self)
        top.pack(fill=tk.X, padx=8, pady=6)

        ttk.Label(top, text="表达式 / 方程:").pack(side=tk.LEFT)
        self.expr_var = tk.StringVar()
        self.expr_entry = ttk.Entry(top, textvariable=self.expr_var, width=60)
        self.expr_entry.pack(side=tk.LEFT, padx=6)

        ttk.Label(top, text="变量:").pack(side=tk.LEFT, padx=(8,0))
        self.var_var = tk.StringVar(value='x')
        self.var_entry = ttk.Entry(top, textvariable=self.var_var, width=6)
        self.var_entry.pack(side=tk.LEFT)

        btn_frame = ttk.Frame(self)
        btn_frame.pack(fill=tk.X, padx=8)

        ops = [
            ("简化", self.do_simplify),
            ("求解", self.do_solve),
            ("导数", self.do_derivative),
            ("不定积分", self.do_integrate),
            ("定积分", self.do_definite_integral),
            ("绘图", self.do_plot),
            ("因式分解", self.do_factor),
            ("展开", self.do_expand),
            ("极限", self.do_limit),
            ("符号输入", self.open_symbol_panel)
        ]
        for (label, cmd) in ops:
            ttk.Button(btn_frame, text=label, command=cmd).pack(side=tk.LEFT, padx=4, pady=6)

        main_pane = ttk.Panedwindow(self, orient=tk.HORIZONTAL)
        main_pane.pack(fill=tk.BOTH, expand=True, padx=8, pady=6)

        left_frame = ttk.Frame(main_pane, width=480)
        right_frame = ttk.Frame(main_pane, width=480)

        main_pane.add(left_frame, weight=1)
        main_pane.add(right_frame, weight=1)

        ttk.Label(left_frame, text="结果:").pack(anchor=tk.W)
        self.output_text = scrolledtext.ScrolledText(left_frame, height=10, wrap=tk.WORD)
        self.output_text.pack(fill=tk.BOTH, expand=False)

        ttk.Label(left_frame, text="步骤 / 解释:").pack(anchor=tk.W, pady=(6,0))
        self.steps_text = scrolledtext.ScrolledText(left_frame, height=14, wrap=tk.WORD)
        self.steps_text.pack(fill=tk.BOTH, expand=True)

        ttk.Label(right_frame, text="绘图:").pack(anchor=tk.W)
        self.fig, self.ax = plt.subplots(figsize=(5,4))
        self.canvas = FigureCanvasTkAgg(self.fig, master=right_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        toolbar = NavigationToolbar2Tk(self.canvas, right_frame)
        toolbar.update()

        self.status = tk.StringVar(value="就绪")
        ttk.Label(self, textvariable=self.status, relief=tk.SUNKEN, anchor=tk.W).pack(fill=tk.X, side=tk.BOTTOM)

    def _set_status(self, txt):
        self.status.set(txt)

    def _clear_outputs(self):
        self.output_text.delete('1.0', tk.END)
        self.steps_text.delete('1.0', tk.END)

    def _parse_input(self, text):
        text = text.strip()
        if text == '':
            raise ValueError("输入为空")
        return text

    def _safe_parse_expr(self, s):
        return parse_expr(s, transformations=transformations)

    def insert_symbol(self, sym):
        self.expr_entry.insert(tk.INSERT, sym)

    def open_symbol_panel(self):
        win = tk.Toplevel(self)
        win.title("符号输入")
        symbols = ['π', '√', '^', '∞', 'sin', 'cos', 'tan', 'log', '∫', '→', '±', '≥', '≤', '≠']
        for sym in symbols:
            ttk.Button(win, text=sym, command=lambda s=sym: self.insert_symbol(s)).pack(side=tk.LEFT, padx=3, pady=3)

    def do_simplify(self):
        self._clear_outputs()
        expr_s = self._parse_input(self.expr_var.get())
        simp = sp.simplify(self._safe_parse_expr(expr_s))
        self.output_text.insert(tk.END, str(simp)+'\n')
        self.steps_text.insert(tk.END, sp.pretty(simp))

    def do_solve(self):
        self._clear_outputs()
        s = self._parse_input(self.expr_var.get())
        varname = self.var_var.get().strip() or 'x'
        var = Symbol(varname)
        if '=' in s:
            left, right = s.split('=',1)
            eq = sp.Eq(self._safe_parse_expr(left), self._safe_parse_expr(right))
            sol = sp.solve(eq, var)
        else:
            sol = sp.solve(self._safe_parse_expr(s), var)
        self.output_text.insert(tk.END, str(sol)+'\n')
        self.steps_text.insert(tk.END, sp.pretty(sol))

    def do_derivative(self):
        self._clear_outputs()
        var = Symbol(self.var_var.get().strip() or 'x')
        d = sp.diff(self._safe_parse_expr(self.expr_var.get()), var)
        self.output_text.insert(tk.END, str(d)+'\n')
        self.steps_text.insert(tk.END, sp.pretty(d))

    def do_integrate(self):
        self._clear_outputs()
        var = Symbol(self.var_var.get().strip() or 'x')
        I = sp.integrate(self._safe_parse_expr(self.expr_var.get()), var)
        self.output_text.insert(tk.END, str(I)+'\n')
        self.steps_text.insert(tk.END, sp.pretty(I))

    def do_definite_integral(self):
        self._clear_outputs()
        var = Symbol(self.var_var.get().strip() or 'x')
        lims = tk.simpledialog.askstring("定积分", "请输入积分上下限: a,b")
        if lims:
            a_s, b_s = lims.split(',')
            a = self._safe_parse_expr(a_s)
            b = self._safe_parse_expr(b_s)
            val = sp.integrate(self._safe_parse_expr(self.expr_var.get()), (var, a, b))
            self.output_text.insert(tk.END, str(val)+'\n')
            self.steps_text.insert(tk.END, sp.pretty(val))

    def do_plot(self):
        self._clear_outputs()
        varname = self.var_var.get().strip() or 'x'
        var = Symbol(varname)
        rng = tk.simpledialog.askstring("绘图范围", "x 范围: xmin,xmax", initialvalue='-10,10')
        if rng:
            xmin_s, xmax_s = rng.split(',')
            xmin = float(self._safe_parse_expr(xmin_s))
            xmax = float(self._safe_parse_expr(xmax_s))
            expr = self._safe_parse_expr(self.expr_var.get())
            f = sp.lambdify(var, expr, modules=['numpy'])
            xs = np.linspace(xmin, xmax, 1000)
            ys = f(xs)
            self.ax.clear()
            self.ax.plot(xs, ys)
            # 加深 x,y 轴
            self.ax.axhline(0, color='black', linewidth=1.5)
            self.ax.axvline(0, color='black', linewidth=1.5)
            self.ax.grid(True)
            self.canvas.draw()

    def do_factor(self):
        self._clear_outputs()
        res = sp.factor(self._safe_parse_expr(self.expr_var.get()))
        self.output_text.insert(tk.END, str(res)+'\n')
        self.steps_text.insert(tk.END, sp.pretty(res))

    def do_expand(self):
        self._clear_outputs()
        res = sp.expand(self._safe_parse_expr(self.expr_var.get()))
        self.output_text.insert(tk.END, str(res)+'\n')
        self.steps_text.insert(tk.END, sp.pretty(res))

    def do_limit(self):
        self._clear_outputs()
        var = Symbol(self.var_var.get().strip() or 'x')
        point = tk.simpledialog.askstring("极限点", "请输入极限趋近点", initialvalue='0')
        dirc = tk.simpledialog.askstring("方向", "1(右),-1(左),0(双侧)", initialvalue='0')
        pt = self._safe_parse_expr(point)
        dir_val = int(dirc)
        res = sp.limit(self._safe_parse_expr(self.expr_var.get()), var, pt, dir='+' if dir_val==1 else '-' if dir_val==-1 else None)
        self.output_text.insert(tk.END, str(res)+'\n')
        self.steps_text.insert(tk.END, sp.pretty(res))

if __name__ == '__main__':
    app = MiniMathApp()
    app.mainloop()
