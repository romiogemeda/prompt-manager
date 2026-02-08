import flet as ft
from src.data.db_manager import DatabaseManager

from src.logic.state import state

class EditorView(ft.Column):
    def __init__(self, app_page, navigate_to):
        super().__init__()
        self._app_page = app_page
        self.navigate_to = navigate_to
        self.db = DatabaseManager()
        self.expand = True
        self.spacing = 0
        
        # Check for editing state
        self.editing_prompt = state.get("editing_prompt")
        header_text = "Edit Prompt" if self.editing_prompt else "New Prompt"

        # Initialize Inputs - Title Field (Document Header Style)
        self.title_field = ft.TextField(
            hint_text="Untitled Prompt",
            text_size=24,
            text_style=ft.TextStyle(weight=ft.FontWeight.BOLD),
            border=ft.InputBorder.UNDERLINE,
            border_color=ft.Colors.GREY_300,
            focused_border_color=ft.Colors.INDIGO,
            autofocus=True,
            bgcolor=ft.Colors.TRANSPARENT,
            content_padding=ft.padding.symmetric(vertical=12, horizontal=0)
        )
        
        # Tags Field (Subtle, Secondary)
        self.tags_field = ft.TextField(
            hint_text="Add tags (comma separated)...",
            prefix_icon=ft.Icons.TAG,
            text_size=14,
            border=ft.InputBorder.OUTLINE,
            border_radius=8,
            border_color=ft.Colors.GREY_300,
            focused_border_color=ft.Colors.INDIGO,
            bgcolor=ft.Colors.WHITE,
            content_padding=ft.padding.symmetric(vertical=12, horizontal=16)
        )
        
        # Prompt Body (The Writer's Canvas - Expanding, Monospace)
        self.content_field = ft.TextField(
            hint_text="Start writing your prompt here...\n\nTip: Use {{variable_name}} for dynamic placeholders.",
            multiline=True,
            expand=True,
            min_lines=20,
            text_size=16,
            text_style=ft.TextStyle(font_family="Roboto Mono"),
            border=ft.InputBorder.NONE,
            bgcolor=ft.Colors.TRANSPARENT,
            content_padding=ft.padding.all(0)
        )

        # Pre-fill if editing
        if self.editing_prompt:
            self.title_field.value = self.editing_prompt['title']
            self.tags_field.value = self.editing_prompt['tags']
            self.content_field.value = self.editing_prompt['content']
            
        # Build Layout
        self.header = self._build_header(header_text)
        self.editor_body = self._build_editor_body()

        self.controls = [
            self.header,
            self.editor_body
        ]
        print("EditorView initialized")

    def _build_header(self, title):
        """Unified header bar matching the Runner page style."""
        return ft.Container(
            height=60,
            padding=ft.padding.symmetric(horizontal=20),
            alignment=ft.Alignment(0, 0),
            bgcolor=ft.Colors.WHITE,
            border=ft.border.only(bottom=ft.border.BorderSide(1, ft.Colors.GREY_200)),
            content=ft.Row(
                controls=[
                    # Left: Back + Title
                    ft.Row([
                        ft.IconButton(
                            ft.Icons.ARROW_BACK,
                            on_click=self.cancel,
                            icon_color=ft.Colors.GREY_700,
                            tooltip="Go back"
                        ),
                        ft.Text(title, size=20, weight="bold", color=ft.Colors.INDIGO_900)
                    ]),
                    # Right: Save Button
                    ft.FilledButton(
                        "Save Prompt",
                        icon=ft.Icons.SAVE,
                        style=ft.ButtonStyle(
                            bgcolor=ft.Colors.INDIGO,
                            color=ft.Colors.WHITE,
                            shape=ft.RoundedRectangleBorder(radius=8)
                        ),
                        height=40,
                        on_click=self.save_prompt
                    )
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN
            )
        )

    def _build_editor_body(self):
        """
        Centered Document Layout:
        - Light gray background (GREY_50) for the outer area
        - White "paper" container centered with max-width of 900px
        - Full-height expanding content area
        """
        # The central "paper" content column
        paper_content = ft.Column(
            controls=[
                # Title Field (Document Header)
                self.title_field,
                
                # Spacing
                ft.Container(height=20),
                
                # Tags Field
                self.tags_field,
                
                # Spacing before body
                ft.Container(height=24),
                
                # Divider line
                ft.Divider(height=1, color=ft.Colors.GREY_200),
                
                # Spacing after divider
                ft.Container(height=24),
                
                # Content Field (Expanding Writer's Canvas)
                ft.Container(
                    content=self.content_field,
                    expand=True,
                    bgcolor=ft.Colors.TRANSPARENT
                )
            ],
            spacing=0,
            expand=True
        )
        
        # The white "Paper" container - centered with max width
        paper_container = ft.Container(
            content=paper_content,
            width=900,
            bgcolor=ft.Colors.WHITE,
            border_radius=12,
            padding=ft.padding.all(40),
            shadow=ft.BoxShadow(
                spread_radius=0,
                blur_radius=20,
                color=ft.Colors.with_opacity(0.06, ft.Colors.BLACK),
                offset=ft.Offset(0, 4)
            ),
            expand=True
        )
        
        # Outer container with light gray background
        return ft.Container(
            expand=True,
            bgcolor=ft.Colors.GREY_50,
            padding=ft.padding.symmetric(vertical=30, horizontal=40),
            alignment=ft.Alignment(0, -1),  # top_center
            content=paper_container
        )

    def cancel(self, e):
        state.set("editing_prompt", None)
        self.navigate_to("/")

    def save_prompt(self, e):
        if not self.title_field.value or not self.content_field.value:
            self._app_page.snack_bar = ft.SnackBar(ft.Text("Title and Content are required!"), open=True)
            self._app_page.update()
            return
            
        tags = [t.strip() for t in self.tags_field.value.split(",") if t.strip()]
        
        # Determine save or update
        if self.editing_prompt:
             self.db.update_prompt(self.editing_prompt['id'], self.title_field.value, self.content_field.value, tags)
             state.set("editing_prompt", None)
        else:
             self.db.add_prompt(self.title_field.value, self.content_field.value, tags)
        
        self.navigate_to("/")