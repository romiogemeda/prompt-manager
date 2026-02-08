import flet as ft
import pyperclip
from src.logic.variable_engine import VariableEngine
from src.logic.state import state

class PlayerView(ft.Column):
    def __init__(self, app_page, navigate_to):
        super().__init__()
        self._app_page = app_page
        self.navigate_to = navigate_to
        self.expand = True
        self.spacing = 0
        self.prompt_data = state.get("current_prompt")
        self.inputs = {}

        if not self.prompt_data:
            self.controls = [ft.Container(content=ft.Text("Error: No prompt selected"), padding=20)]
            return

        # Extract variables
        self.raw_text = self.prompt_data['content']
        self.variables = VariableEngine.extract_variables(self.raw_text)
        
        # Initialize preview text control
        self.preview_text = ft.Text(
            value=self.raw_text,
            size=16,
            selectable=True,
            font_family="Roboto Mono",
            color=ft.Colors.GREY_800
        )
        
        # Build new layout structure
        self.header = self._build_header()
        self.split_view = self._build_split_view()

        self.controls = [
            self.header,
            self.split_view
        ]
        
        # Don't call update during init
        if self.inputs:
             self.update_preview(init=True)
             
        print("PlayerView initialized")

    def _build_header(self):
        return ft.Container(
            height=60,
            padding=ft.padding.symmetric(horizontal=20),
            alignment=ft.Alignment(0, 0),
            bgcolor=ft.Colors.WHITE,
            border=ft.border.only(bottom=ft.border.BorderSide(1, ft.Colors.GREY_200)),
            content=ft.Row(
                controls=[
                    # Left: Back Button + Title
                    ft.Row([
                        ft.IconButton(ft.Icons.ARROW_BACK, on_click=lambda _: self.navigate_to("/"), icon_color=ft.Colors.GREY_700),
                        ft.Text(self.prompt_data['title'], size=20, weight="bold", color=ft.Colors.INDIGO_900)
                    ]),
                    # Right: Copy Button
                    ft.FilledButton(
                        "Copy Result",
                        icon=ft.Icons.COPY,
                        style=ft.ButtonStyle(
                            bgcolor=ft.Colors.INDIGO,
                            color=ft.Colors.WHITE,
                            shape=ft.RoundedRectangleBorder(radius=8)
                        ),
                        height=40,
                        on_click=self.copy_text
                    )
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN
            )
        )

    def _build_split_view(self):
        return ft.Row(
            expand=True,
            spacing=0,
            controls=[
                self._build_left_panel(),
                self._build_right_panel()
            ]
        )

    def _build_left_panel(self):
        input_controls = []
        
        # Inputs Form
        if self.variables:
            for var in self.variables:
                label = var.replace("_", " ").title()
                field = ft.TextField(
                    label=label,
                    border="outline",
                    border_radius=8,
                    bgcolor=ft.Colors.WHITE,
                    on_change=self.update_preview_event
                )
                self.inputs[var] = field
                input_controls.append(field)
        else:
            # Empty state
            input_controls.append(ft.Container(
                content=ft.Column([
                    ft.Text("This prompt has no dynamic variables.", size=16, color=ft.Colors.GREY_600),
                    ft.Text("You can copy the result directly from the preview.", size=14, color=ft.Colors.GREY_500),
                ]),
                padding=20,
                bgcolor=ft.Colors.GREY_50,
                border_radius=8
            ))

        return ft.Container(
            content=ft.Column(input_controls, scroll=ft.ScrollMode.AUTO, spacing=20),
            expand=4,  # 40% width
            padding=30,
            bgcolor=ft.Colors.WHITE
        )

    def _build_right_panel(self):
        return ft.Container(
            expand=6,  # 60% width
            bgcolor=ft.Colors.GREY_50, # Updated background
            padding=40, # Updated padding
            alignment=ft.Alignment(0, -1), # Updated alignment
            content=ft.Container( # The "Paper Card"
                content=ft.Column(
                    controls=[
                        # Small Caps Header
                        ft.Text("PREVIEW", size=10, weight="bold", color=ft.Colors.GREY_400),
                        ft.Divider(height=10, color=ft.Colors.TRANSPARENT),
                        # Preview Text
                        ft.Column(
                            controls=[self.preview_text],
                            scroll=ft.ScrollMode.AUTO,
                            expand=True
                        )
                    ],
                    spacing=0,
                    expand=True
                ),
                bgcolor=ft.Colors.WHITE,
                border_radius=12,
                padding=30,
                shadow=ft.BoxShadow(
                    spread_radius=1,
                    blur_radius=20,
                    color=ft.Colors.with_opacity(0.06, ft.Colors.BLACK),
                    offset=ft.Offset(0, 4)
                ),
            )
        )

    def update_preview_event(self, e):
        self.update_preview()

    def update_preview(self, init=False):
        compiled = self.raw_text
        for var, field in self.inputs.items():
            placeholder = "{{" + var + "}}"
            if field.value and field.value.strip():
                compiled = compiled.replace(placeholder, field.value)
        
        self.preview_text.value = compiled
        if not init and self.preview_text.page:
            self.preview_text.update()

    def copy_text(self, e):
        pyperclip.copy(self.preview_text.value)
        self._app_page.snack_bar = ft.SnackBar(ft.Text("Copied to clipboard!"), open=True)
        self._app_page.update()