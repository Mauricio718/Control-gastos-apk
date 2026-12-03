import os
import sqlite3
from datetime import datetime

from kivy.app import App
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.popup import Popup
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.core.window import Window

BG = (16/255, 21/255, 18/255, 1)
SIDEBAR = (6/255, 8/255, 7/255, 1)
CARD = (32/255, 45/255, 36/255, 1)
GREEN = (0/255, 109/255, 33/255, 1)
LIGHT = (46/255, 235/255, 125/255, 1)
WHITE = (241/255, 245/255, 242/255, 1)
GRAY = (148/255, 148/255, 148/255, 1)
RED = (185/255, 75/255, 75/255, 1)

CATEGORIAS = [
    "Comida", "Transporte", "Agua", "Electricidad (Luz)", "Gas",
    "Internet", "Telefonía", "Alquiler", "Impuestos", "Entretenimiento",
    "Estudio", "Xbox Game Pass", "Spotify", "YT Music", "Netflix",
    "Amazon", "Hulu", "Disney+"
]


def make_label(text, size=16, color=WHITE, height=None, bold=False):
    return Label(
        text=str(text), color=color, font_size=sp(size),
        bold=bold, size_hint_y=None, height=dp(height or 34),
        halign="left", valign="middle"
    )


def sp(value):
    return dp(value)


class GastosApp(App):
    def build(self):
        self.title = "Control personal de gastos"
        Window.clearcolor = BG
        self.conn = sqlite3.connect(os.path.join(self.user_data_dir, "Gastos.db"))
        self.cursor = self.conn.cursor()
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS gastos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fecha TEXT NOT NULL,
                categoria TEXT NOT NULL,
                monto REAL NOT NULL,
                descripcion TEXT
            )
        """)
        self.conn.commit()

        self.sm = ScreenManager()
        self.sm.add_widget(self.make_dashboard_screen())
        self.sm.add_widget(self.make_movements_screen())
        self.sm.add_widget(self.make_new_screen())
        self.show_dashboard()
        return self.sm

    def base_screen(self, name, title):
        screen = Screen(name=name)
        root = BoxLayout(orientation="vertical", padding=dp(14), spacing=dp(10))
        root.add_widget(make_label("◈ CONTROL PERSONAL DE GASTOS", 17, LIGHT, 42, True))
        root.add_widget(make_label(title, 24, WHITE, 48, True))
        nav = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(6))
        nav.add_widget(self.nav_button("Dashboard", self.show_dashboard))
        nav.add_widget(self.nav_button("Movimientos", self.show_movements))
        nav.add_widget(self.nav_button("+ Nuevo", self.show_new))
        root.add_widget(nav)
        screen.add_widget(root)
        screen.content_box = root
        return screen

    def nav_button(self, text, callback):
        return self.button(text, callback, GREEN, height=42, font_size=13)

    def button(self, text, callback, color=GREEN, height=48, font_size=15):
        btn = Button(
            text=text, size_hint_y=None, height=dp(height),
            background_normal="", background_color=color,
            color=WHITE, font_size=sp(font_size), bold=True
        )
        btn.bind(on_release=lambda *_: callback())
        return btn

    def make_dashboard_screen(self):
        s = self.base_screen("dashboard", "Dashboard")
        body = BoxLayout(orientation="vertical", spacing=dp(9))
        body.add_widget(make_label("¡Bienvenido a tus finanzas!", 18, WHITE, 38, True))
        body.add_widget(make_label("Resumen general de tus gastos personales.", 13, GRAY, 30))
        self.total_label = make_label("", 17, LIGHT, 42, True)
        self.month_label = make_label("", 16, WHITE, 38, True)
        self.count_label = make_label("", 15, GRAY, 34)
        for widget in (self.total_label, self.month_label, self.count_label):
            body.add_widget(self.panel(widget))
        body.add_widget(make_label("Distribución por categoría", 16, LIGHT, 38, True))
        self.category_list = GridLayout(cols=1, spacing=dp(4), size_hint_y=None)
        self.category_list.bind(minimum_height=self.category_list.setter("height"))
        scroll = ScrollView()
        scroll.add_widget(self.category_list)
        body.add_widget(scroll)
        body.add_widget(self.button("+ REGISTRAR NUEVO GASTO", self.show_new))
        s.content_box.add_widget(body)
        return s

    def panel(self, child):
        box = BoxLayout(orientation="vertical", padding=dp(10), size_hint_y=None, height=dp(58))
        from kivy.graphics import Color, RoundedRectangle
        with box.canvas.before:
            Color(*CARD)
            box.bg_rect = RoundedRectangle(pos=box.pos, size=box.size, radius=[dp(8)])
        box.bind(pos=lambda obj, val: setattr(obj.bg_rect, "pos", val),
                 size=lambda obj, val: setattr(obj.bg_rect, "size", val))
        box.add_widget(child)
        return box

    def make_movements_screen(self):
        s = self.base_screen("movements", "Movimientos")
        body = BoxLayout(orientation="vertical", spacing=dp(8))
        body.add_widget(make_label("Historial de gastos registrados", 13, GRAY, 30))
        self.movements_list = GridLayout(cols=1, spacing=dp(6), size_hint_y=None)
        self.movements_list.bind(minimum_height=self.movements_list.setter("height"))
        scroll = ScrollView()
        scroll.add_widget(self.movements_list)
        body.add_widget(scroll)
        body.add_widget(self.button("+ Nuevo gasto", self.show_new))
        s.content_box.add_widget(body)
        return s

    def make_new_screen(self):
        s = self.base_screen("new", "Nuevo movimiento")
        body = BoxLayout(orientation="vertical", spacing=dp(8))
        body.add_widget(make_label("Categoría", 14, WHITE, 28, True))
        self.category_input = Spinner(
            text=CATEGORIAS[0], values=CATEGORIAS,
            size_hint_y=None, height=dp(48),
            background_normal="", background_color=CARD, color=WHITE
        )
        body.add_widget(self.category_input)
        body.add_widget(make_label("Monto ($)", 14, WHITE, 28, True))
        self.amount_input = TextInput(
            hint_text="Ej.: 2500.50", multiline=False, input_filter="float",
            size_hint_y=None, height=dp(48), background_color=CARD,
            foreground_color=WHITE, hint_text_color=GRAY, cursor_color=LIGHT,
            padding=[dp(12), dp(12)]
        )
        body.add_widget(self.amount_input)
        body.add_widget(make_label("Descripción", 14, WHITE, 28, True))
        self.description_input = TextInput(
            hint_text="Detalle (opcional)", multiline=False,
            size_hint_y=None, height=dp(48), background_color=CARD,
            foreground_color=WHITE, hint_text_color=GRAY, cursor_color=LIGHT,
            padding=[dp(12), dp(12)]
        )
        body.add_widget(self.description_input)
        body.add_widget(self.button("GUARDAR GASTO", self.save_expense))
        body.add_widget(self.button("CANCELAR", self.show_dashboard, SIDEBAR))
        body.add_widget(Label())
        s.content_box.add_widget(body)
        return s

    def show_dashboard(self):
        self.refresh_dashboard()
        self.sm.current = "dashboard"

    def show_movements(self):
        self.refresh_movements()
        self.sm.current = "movements"

    def show_new(self):
        self.amount_input.text = ""
        self.description_input.text = ""
        self.category_input.text = CATEGORIAS[0]
        self.sm.current = "new"

    def totals(self):
        self.cursor.execute("SELECT COALESCE(SUM(monto), 0) FROM gastos")
        total = self.cursor.fetchone()[0]
        month = datetime.now().strftime("%Y-%m")
        self.cursor.execute(
            "SELECT COALESCE(SUM(monto), 0) FROM gastos WHERE fecha LIKE ?",
            (month + "%",)
        )
        month_total = self.cursor.fetchone()[0]
        self.cursor.execute("SELECT COUNT(*) FROM gastos")
        count = self.cursor.fetchone()[0]
        return total, month_total, count

    def money(self, value):
        return "$ {:,.2f}".format(value)

    def refresh_dashboard(self):
        total, month_total, count = self.totals()
        self.total_label.text = "GASTOS TOTALES     " + self.money(total)
        self.month_label.text = "GASTOS DEL MES     " + self.money(month_total)
        self.count_label.text = "MOVIMIENTOS REGISTRADOS     " + str(count)
        self.category_list.clear_widgets()
        self.cursor.execute("""
            SELECT categoria, SUM(monto) FROM gastos
            GROUP BY categoria ORDER BY SUM(monto) DESC
        """)
        rows = self.cursor.fetchall()
        if not rows:
            self.category_list.add_widget(make_label(
                "Todavía no tienes gastos registrados.\nAgrega tu primer movimiento.",
                14, GRAY, 70
            ))
        else:
            for category, amount in rows:
                self.category_list.add_widget(self.panel(
                    make_label(category + "     " + self.money(amount), 14, WHITE, 34)
                ))

    def refresh_movements(self):
        self.movements_list.clear_widgets()
        self.cursor.execute("""
            SELECT id, fecha, categoria, monto, descripcion
            FROM gastos ORDER BY id DESC
        """)
        rows = self.cursor.fetchall()
        if not rows:
            self.movements_list.add_widget(make_label("No hay movimientos todavía.", 14, GRAY, 50))
        for gasto_id, fecha, category, amount, description in rows:
            card = BoxLayout(orientation="vertical", padding=dp(8), spacing=dp(4),
                             size_hint_y=None, height=dp(112))
            card.add_widget(make_label(
                "{}  |  {}".format(category, self.money(amount)), 15, LIGHT, 30, True
            ))
            card.add_widget(make_label(
                "{}  |  {}".format(fecha, description or "Sin descripción"), 12, WHITE, 28
            ))
            card.add_widget(self.button(
                "Eliminar movimiento", lambda gid=gasto_id: self.delete_expense(gid),
                RED, height=34, font_size=12
            ))
            self.movements_list.add_widget(self.panel(card))

    def save_expense(self):
        raw = self.amount_input.text.strip().replace(",", ".")
        try:
            amount = float(raw)
            if amount <= 0:
                raise ValueError
        except ValueError:
            self.message("Monto inválido", "Ingresá un monto numérico mayor que cero.")
            return
        self.cursor.execute("""
            INSERT INTO gastos (fecha, categoria, monto, descripcion)
            VALUES (?, ?, ?, ?)
        """, (
            datetime.now().strftime("%Y-%m-%d"),
            self.category_input.text,
            amount,
            self.description_input.text.strip()
        ))
        self.conn.commit()
        self.message("Éxito", "Gasto registrado correctamente.")
        self.show_dashboard()

    def delete_expense(self, gasto_id):
        self.cursor.execute("DELETE FROM gastos WHERE id = ?", (gasto_id,))
        self.conn.commit()
        self.refresh_movements()
        self.refresh_dashboard()

    def message(self, title, message):
        content = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(12))
        content.add_widget(Label(text=message, color=WHITE))
        popup = Popup(title=title, content=content, size_hint=(.85, .35))
        content.add_widget(self.button("Aceptar", popup.dismiss, height=40))
        popup.open()

    def on_stop(self):
        if hasattr(self, "conn"):
            self.conn.close()


if __name__ == "__main__":
    GastosApp().run()
