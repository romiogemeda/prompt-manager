import flet as ft

class PromptCard(ft.Container):
    def __init__(self, prompt_data, on_play, on_delete, on_edit):
        super().__init__()
        self.prompt_data = prompt_data
        self.on_play = on_play
        self.on_delete = on_delete
        self.on_edit = on_edit
        
        # Style
        self.border = ft.border.all(1, ft.Colors.OUTLINE_VARIANT)
        self.border_radius = 8
        self.padding = 15
        self.bgcolor = ft.Colors.SURFACE
        # Reduce shadow opacity slightly for a cleaner look
        self.shadow = ft.BoxShadow(
            spread_radius=0,
            blur_radius=2,
            color=ft.Colors.with_opacity(0.05, ft.Colors.BLACK),
            offset=ft.Offset(0, 2),
        )

        # Zone A: Header
        has_vars = "{{" in prompt_data['content']
        icon = ft.Icons.FLASH_ON if has_vars else ft.Icons.TEXT_FIELDS
        icon_color = ft.Colors.YELLOW_600 if has_vars else ft.Colors.GREY_400
        
        header_row = ft.Row(
            controls=[
                # Icon (fixed width)
                ft.Icon(icon, color=icon_color, size=20),
                # Title (expandable with proper truncation)
                ft.Container(
                    content=ft.Text(
                        prompt_data['title'], 
                        weight="bold", 
                        size=16, 
                        no_wrap=True, 
                        overflow=ft.TextOverflow.ELLIPSIS
                    ),
                    expand=True,
                    padding=ft.padding.only(left=8, right=8)
                ),
                # Menu button (fixed width)
                ft.PopupMenuButton(
                    icon=ft.Icons.MORE_VERT,
                    items=[
                        ft.PopupMenuItem(
                            content=ft.Row([ft.Icon(ft.Icons.EDIT), ft.Text("Edit")]),
                            on_click=lambda _: self.on_edit(self.prompt_data)
                        ),
                        ft.PopupMenuItem(
                            content=ft.Row([ft.Icon(ft.Icons.DELETE_OUTLINE), ft.Text("Delete")]),
                            on_click=lambda _: self.on_delete(self.prompt_data['id'])
                        ),
                    ]
                )
            ],
            alignment=ft.MainAxisAlignment.START,
            spacing=0
        )

        # Zone B: Body
        body_content = ft.Text(
            prompt_data['content'], 
            size=14, 
            color=ft.Colors.GREY_700, # Darker gray text
            max_lines=3, 
            overflow=ft.TextOverflow.ELLIPSIS, 
            expand=True
        )

        # Zone C: Footer
        tags_list = [t.strip() for t in prompt_data['tags'].split(",") if t.strip()]
        
        # Limit visible tags and create "+N more" indicator
        max_visible_tags = 4
        visible_tags = tags_list[:max_visible_tags]
        remaining_count = len(tags_list) - max_visible_tags
        
        # Build tag pills
        tag_controls = [self._build_tag_pill(tag) for tag in visible_tags]
        
        # Add "+N more" indicator if there are hidden tags
        if remaining_count > 0:
            tag_controls.append(
                ft.Container(
                    content=ft.Text(f"+{remaining_count}", size=10, weight="bold", color=ft.Colors.GREY_600),
                    bgcolor=ft.Colors.GREY_100,
                    padding=ft.padding.symmetric(horizontal=8, vertical=4),
                    border_radius=10,
                )
            )
        
        # Tags in a scrollable, width-constrained container
        tags_container = ft.Container(
            content=ft.Row(
                controls=tag_controls,
                spacing=5,
                scroll=ft.ScrollMode.AUTO,
                wrap=False  # Prevent wrapping to keep single line
            ),
            expand=True,  # Take available space
            padding=ft.padding.only(right=10)  # Space before button
        )
        
        # Upgraded Run Button with minimum width guarantee
        run_button = ft.Container(
            content=ft.ElevatedButton(
                "Run",
                icon=ft.Icons.PLAY_ARROW,
                color=ft.Colors.WHITE,
                bgcolor=ft.Colors.INDIGO,
                style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=6), padding=10),
                height=32,
                on_click=lambda _: self.on_play(self.prompt_data)
            ),
            width=80,  # Fixed width to prevent shrinking
        )

        footer_row = ft.Row(
            controls=[
                tags_container,
                run_button
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER
        )

        self.content = ft.Column(
            controls=[
                header_row,
                ft.Divider(height=1, thickness=1),
                ft.Container(content=body_content, expand=True, padding=ft.padding.symmetric(vertical=5)),
                footer_row
            ],
            spacing=5
        )

    def _build_tag_pill(self, tag):
        # Sync colors with sidebar logic
        tag_lower = tag.lower()
        if "coding" in tag_lower:
            bg_color = ft.Colors.BLUE_50
            text_color = ft.Colors.BLUE
        elif "marketing" in tag_lower:
            bg_color = ft.Colors.GREEN_50
            text_color = ft.Colors.GREEN
        elif "creative" in tag_lower:
            bg_color = ft.Colors.PURPLE_50
            text_color = ft.Colors.PURPLE
        else:
            bg_color = ft.Colors.BLUE_GREY_50
            text_color = ft.Colors.GREY_700

        return ft.Container(
            content=ft.Text(tag, size=10, weight="bold", color=text_color),
            bgcolor=bg_color,
            padding=ft.padding.symmetric(horizontal=8, vertical=4),
            border_radius=10,
        )