import re
from decimal import Decimal, DivisionByZero, InvalidOperation

import flet as ft

OPS = "+−×÷"
NUM = r"\d+\.?\d*(?:E[+-]?\d+)?"
LAST = re.compile(rf"(\(-{NUM}\)|{NUM})$")


def calculate(expr):
    expr = expr.rstrip(OPS)
    tokens = re.findall(rf"\(-{NUM}\)|{NUM}|[+−×÷]", expr)
    stack, op = [], "+"
    for t in tokens:
        if t in OPS:
            op = t
            continue
        n = Decimal(t.strip("()"))
        if op == "+":
            stack.append(n)
        elif op == "−":
            stack.append(-n)
        elif op == "×":
            stack[-1] *= n
        else:
            stack[-1] /= n
    return sum(stack, Decimal(0))


def fmt(n):
    if n == 0:
        return "0"
    n = +n.normalize()
    s = f"{n:f}" if -10 < n.adjusted() < 15 else f"{n:.10E}"
    return f"({s})" if s.startswith("-") else s


def press(expr, key):
    m = LAST.search(expr)
    last = m.group(1) if m else ""
    try:
        if key == "C":
            return ""
        if key == "⌫":
            return expr[: m.start()] if last.endswith(")") else expr[:-1]
        if key == "=":
            return fmt(calculate(expr)) if expr else ""
        if key in OPS:
            return expr.rstrip(OPS + ".") + key if expr else ""
        if key in ("±", "%"):
            if not last:
                return expr
            n = Decimal(last.strip("()"))
            return expr[: m.start()] + fmt(-n if key == "±" else n / 100)
        if last.endswith(")") or "E" in last:
            return expr
        if key == ".":
            return expr if "." in last else expr + ("." if last else "0.")
        if last == "0":
            return expr[:-1] + key
        return expr + key
    except (DivisionByZero, InvalidOperation, ArithmeticError, IndexError):
        return "Ошибка"


def white(a):
    return ft.Colors.with_opacity(a, ft.Colors.WHITE)


def glass(content, radius, tint=ft.Colors.WHITE, strength=0.12, **kw):
    """Стеклянная поверхность: блик сверху слева и светлая кромка."""
    return ft.Container(
        content=content,
        border_radius=radius,
        border=ft.Border.all(1, white(0.28)),
        gradient=ft.LinearGradient(
            begin=ft.Alignment(-1, -1),
            end=ft.Alignment(1, 1),
            colors=[
                ft.Colors.with_opacity(strength + 0.14, tint),
                ft.Colors.with_opacity(strength, tint),
            ],
        ),
        **kw,
    )


def main(page: ft.Page):
    page.title = "Glass Calc"
    page.padding = 0
    page.theme_mode = ft.ThemeMode.DARK
    page.theme = page.dark_theme = ft.Theme(color_scheme_seed="#7C5CFF")

    expr = ""
    history = ft.Text("", size=20, color=white(0.6), text_align=ft.TextAlign.END)
    result = ft.Text("0", size=56, weight=ft.FontWeight.W_300, max_lines=1,
                     color=ft.Colors.WHITE, text_align=ft.TextAlign.END)

    def on_key(key):
        nonlocal expr
        if expr == "Ошибка":
            expr = ""
        history.value = expr if key == "=" else ""
        expr = press(expr, key)
        result.value = expr or "0"
        result.size = 56 if len(result.value) < 11 else 34
        page.update()

    def button(key):
        tint, strength = ft.Colors.WHITE, 0.07
        if key in OPS:
            tint, strength = "#9B7BFF", 0.35
        elif key == "=":
            tint, strength = "#FF6FAE", 0.65
        elif key in ("C", "⌫", "%"):
            tint, strength = "#5EE7F2", 0.22
        return glass(
            ft.Text(key, size=28, color=ft.Colors.WHITE),
            36, tint, strength,
            height=72, expand=True, ink=True,
            alignment=ft.Alignment(0, 0),
            on_click=lambda _: on_key(key),
        )

    def blob(color, size, **pos):
        return ft.Container(width=size, height=size, border_radius=size / 2,
                            bgcolor=color, **pos)

    rows = [["C", "⌫", "%", "÷"], ["7", "8", "9", "×"], ["4", "5", "6", "−"],
            ["1", "2", "3", "+"], ["±", "0", ".", "="]]
    keypad = glass(
        ft.Column([ft.Row([button(k) for k in r], spacing=10) for r in rows],
                  spacing=10, tight=True),
        40, strength=0.04, padding=12, blur=24,
    )
    screen = glass(
        ft.Column([history, result], alignment=ft.MainAxisAlignment.END,
                  horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
        32, strength=0.05, padding=24, blur=24, expand=True,
    )

    page.add(
        ft.Stack(
            expand=True,
            controls=[
                ft.Container(left=0, top=0, right=0, bottom=0, bgcolor="#140F2E"),
                blob("#7C5CFF", 260, left=-70, top=30),
                blob("#FF5C9A", 200, right=-60, top=230),
                blob("#20C9D9", 240, left=-40, bottom=40),
                blob("#FFB357", 130, right=20, bottom=-30),
                ft.Container(
                    left=0, top=0, right=0, bottom=0,
                    content=ft.SafeArea(
                        expand=True,
                        content=ft.Container(
                            padding=16,
                            content=ft.Column([screen, keypad], spacing=12),
                        ),
                    ),
                ),
            ],
        )
    )


ft.run(main)
