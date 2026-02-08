import flet as ft
from src.data.db_manager import DatabaseManager
from src.ui.components.prompt_card import PromptCard
from src.logic.state import state

# Tag colors for visual variety
TAG_COLORS = [
    ft.Colors.BLUE,
    ft.Colors.GREEN,
    ft.Colors.PURPLE,
    ft.Colors.ORANGE,
    ft.Colors.TEAL,
    ft.Colors.PINK,
    ft.Colors.AMBER,
    ft.Colors.CYAN,
]

class DashboardView(ft.Row):
    def __init__(self, app_page, navigate_to):
        super().__init__()
        self._app_page = app_page
        self.navigate_to = navigate_to
        self.db = DatabaseManager()
        self.expand = True
        self.spacing = 0 # No spacing between sidebar and content

        # Filter state: "all", "recent", or a tag name like "#coding"
        self.current_filter = "all"
        self._previous_filter = None  # Track previous selection for efficient updates
        
        # Store nav item references for updating selection state
        self.nav_items = {}
        self.tag_items = {}
        
        # In-memory cache for all prompts (avoids repeated DB queries)
        self._all_prompts_cache = []

        # Initialize Grid
        self.grid = ft.GridView(
            expand=True, 
            runs_count=3, 
            max_extent=350, 
            child_aspect_ratio=1.2, 
            spacing=20, 
            run_spacing=20,
            padding=20
        )
        
        # Initialize Search
        self.search_bar = ft.TextField(
            hint_text="Search prompts...", 
            on_change=self.filter_prompts, 
            expand=True,
            height=40,
            content_padding=10,
            text_size=14,
            border_radius=8
        )

        # Container for dynamic tags section
        self.tags_column = ft.Column(spacing=0)

        # Build Layout Parts
        self.sidebar = self._build_sidebar()
        self.main_content = self._build_main_content()

        self.controls = [
            self.sidebar,
            self.main_content
        ]
        
        # Load prompts and tags into memory cache
        self._refresh_cache()
        self.prompts = self._all_prompts_cache
        self._populate_grid(self.prompts)
        self._load_tags()
        print(f"DashboardView initialized with {len(self.prompts)} prompts")

    def _build_sidebar(self):
        return ft.Container(
            width=250,
            bgcolor=ft.Colors.GREY_100,
            border=ft.border.only(right=ft.border.BorderSide(1, ft.Colors.GREY_200)),
            padding=ft.padding.only(left=20, right=20, bottom=20),
            content=ft.Column(
                spacing=0,
                controls=[
                    # Header section - matches main content header height
                    ft.Container(
                        height=60,
                        alignment=ft.Alignment(-1, 0),  # Left-center alignment
                        border=ft.border.only(bottom=ft.border.BorderSide(1, ft.Colors.GREY_200)),
                        content=ft.Text("Prompt Manager", size=20, weight="bold", color=ft.Colors.INDIGO),
                    ),
                    
                    # Navigation section with top padding
                    ft.Container(height=15),  # Spacing after the divider line
                    ft.Text("LIBRARY", size=12, weight="bold", color=ft.Colors.GREY_500),
                    self._build_nav_item("All Prompts", ft.Icons.DASHBOARD, filter_key="all"),
                    self._build_nav_item("Recent", ft.Icons.HISTORY, filter_key="recent"),
                    
                    ft.Divider(height=20, thickness=1),
                    
                    # Tags header
                    ft.Text("TAGS", size=12, weight="bold", color=ft.Colors.GREY_500),
                    # Dynamic tags container
                    self.tags_column,
                ],
            )
        )

    def _build_nav_item(self, label, icon, filter_key):
        """Build a clickable navigation item with selection state."""
        is_selected = self.current_filter == filter_key
        
        container = ft.Container(
            content=ft.Row([
                ft.Icon(icon, size=18, color=ft.Colors.INDIGO if is_selected else ft.Colors.GREY_600),
                ft.Text(label, size=14, weight="w500", color=ft.Colors.INDIGO if is_selected else ft.Colors.GREY_700),
            ]),
            padding=10,
            border_radius=8,
            bgcolor=ft.Colors.BLUE_50 if is_selected else None,
            on_click=lambda _: self._apply_filter(filter_key),
            data=filter_key  # Store filter key for reference
        )
        
        # Store reference for later updates
        self.nav_items[filter_key] = container
        return container

    def _build_tag_row(self, tag_name, color, count=0):
        """Build a clickable tag row with selection state."""
        is_selected = self.current_filter == tag_name
        
        container = ft.Container(
            content=ft.Row([
                ft.Container(width=8, height=8, border_radius=4, bgcolor=color),
                ft.Text(tag_name, size=13, color=ft.Colors.INDIGO if is_selected else ft.Colors.GREY_700, weight="w500" if is_selected else None),
                ft.Container(expand=True),  # Spacer
                ft.Text(str(count), size=11, color=ft.Colors.GREY_500),
            ]),
            padding=ft.padding.symmetric(horizontal=10, vertical=8),
            border_radius=8,
            bgcolor=ft.Colors.BLUE_50 if is_selected else None,
            on_click=lambda _: self._apply_filter(tag_name),
            data=tag_name
        )
        
        # Store reference for later updates
        self.tag_items[tag_name] = container
        return container

    def _load_tags(self):
        """Load tags from database and populate the tags section."""
        # Clean up any orphaned tags first
        self.db.cleanup_orphaned_data()
        tags = self.db.get_all_tags()
        self.tags_column.controls.clear()
        self.tag_items.clear()
        
        for i, tag_data in enumerate(tags):
            color = TAG_COLORS[i % len(TAG_COLORS)]
            tag_row = self._build_tag_row(tag_data["name"], color, tag_data["count"])
            self.tags_column.controls.append(tag_row)
        
        # Show message if no tags exist
        if not tags:
            self.tags_column.controls.append(
                ft.Container(
                    content=ft.Text("No tags yet", size=12, color=ft.Colors.GREY_400, italic=True),
                    padding=ft.padding.symmetric(horizontal=10, vertical=8)
                )
            )

    def _refresh_cache(self):
        """Refresh the in-memory prompts cache from database."""
        self._all_prompts_cache = self.db.get_all_prompts()

    def _filter_prompts_in_memory(self, filter_key):
        """Filter prompts from cache without database queries."""
        if filter_key == "all":
            return self._all_prompts_cache[:]
        elif filter_key == "recent":
            # Sort by id descending (newer prompts have higher ids) and take top 10
            sorted_prompts = sorted(self._all_prompts_cache, key=lambda p: p['id'], reverse=True)
            return sorted_prompts[:10]
        else:
            # Tag filter - match tag name in the tags string
            tag_lower = filter_key.strip().lower()
            return [
                p for p in self._all_prompts_cache
                if tag_lower in [t.strip().lower() for t in p['tags'].split(',') if t.strip()]
            ]

    def _update_selection_state(self, old_key, new_key):
        """Update only the changed selection states (2 items max)."""
        all_items = {**self.nav_items, **self.tag_items}
        
        # Deselect old item
        if old_key and old_key in all_items:
            container = all_items[old_key]
            container.bgcolor = None
            row = container.content
            if old_key in self.nav_items:
                row.controls[0].color = ft.Colors.GREY_600
                row.controls[1].color = ft.Colors.GREY_700
            else:
                row.controls[1].color = ft.Colors.GREY_700
                row.controls[1].weight = None
        
        # Select new item
        if new_key and new_key in all_items:
            container = all_items[new_key]
            container.bgcolor = ft.Colors.BLUE_50
            row = container.content
            if new_key in self.nav_items:
                row.controls[0].color = ft.Colors.INDIGO
                row.controls[1].color = ft.Colors.INDIGO
            else:
                row.controls[1].color = ft.Colors.INDIGO
                row.controls[1].weight = "w500"

    def _apply_filter(self, filter_key):
        """Apply a filter and update the grid (optimized with in-memory filtering)."""
        if filter_key == self.current_filter:
            return  # Skip if clicking the same filter
        
        old_filter = self.current_filter
        self.current_filter = filter_key
        self.search_bar.value = ""  # Clear search when changing filter
        
        # Filter in memory (no database query!)
        self.prompts = self._filter_prompts_in_memory(filter_key)
        
        # Update grid
        self._populate_grid(self.prompts)
        
        # Update only the 2 changed selection states
        self._update_selection_state(old_filter, filter_key)
        
        # Update the page
        self.update()
        print(f"Filter applied: {filter_key}, showing {len(self.prompts)} prompts")

    def _build_main_content(self):
        return ft.Container(
            expand=True,
            content=ft.Column(
                controls=[
                    # Header
                    ft.Container(
                        height=60,
                        padding=ft.padding.symmetric(horizontal=20),
                        alignment=ft.Alignment(0, 0),
                        border=ft.border.only(bottom=ft.border.BorderSide(1, ft.Colors.GREY_200)),
                        content=ft.Row([
                            self.search_bar,
                            ft.FilledButton(
                                "New Prompt",
                                icon=ft.Icons.ADD,
                                style=ft.ButtonStyle(
                                    bgcolor=ft.Colors.INDIGO,
                                    color=ft.Colors.WHITE,
                                    shape=ft.RoundedRectangleBorder(radius=8)
                                ),
                                height=40,
                                on_click=lambda _: self.go_to_editor(None)
                            )
                        ])
                    ),
                    # Grid Area
                    ft.Container(
                        content=self.grid,
                        expand=True,
                        padding=0 # Grid has its own padding
                    )
                ],
                spacing=0
            )
        )

    def _populate_grid(self, prompts):
        """Populate grid without calling update (for init)"""
        self.grid.controls.clear()
        for p in prompts:
            card = PromptCard(
                p, 
                on_play=self.go_to_player,
                on_delete=self.delete_prompt,
                on_edit=self.go_to_editor
            )
            self.grid.controls.append(card)

    def go_to_editor(self, prompt_data=None):
        """Navigate to editor, setting state if editing."""
        state.set("editing_prompt", prompt_data)
        self.navigate_to("/editor")

    def load_prompts(self):
        """Reload prompts from database and refresh the view."""
        # Refresh cache from database (needed after add/edit/delete)
        self._refresh_cache()
        # Re-apply current filter using cached data
        self.prompts = self._filter_prompts_in_memory(self.current_filter)
        self._populate_grid(self.prompts)
        self._load_tags()
        self.update()

    def filter_prompts(self, e):
        query = self.search_bar.value.lower()
        filtered = [p for p in self.prompts if query in p['title'].lower() or query in p['tags'].lower()]
        self._populate_grid(filtered)
        self.update()

    def go_to_player(self, prompt_data):
        state.set("current_prompt", prompt_data)
        self.navigate_to("/player")

    def delete_prompt(self, prompt_id):
        self.db.delete_prompt(prompt_id)
        # Cleanup will be called in load_prompts -> _load_tags
        self.load_prompts()
