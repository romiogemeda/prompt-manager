import flet as ft
from src.ui.views.dashboard import DashboardView
from src.ui.views.editor import EditorView
from src.ui.views.player import PlayerView

def main(page: ft.Page):
    page.title = "Prompt Manager MVP"
    page.theme_mode = ft.ThemeMode.LIGHT
    
    # New window management syntax
    page.window.width = 900
    page.window.height = 700
    page.window.maximized = False
    page.window.resizable = True
    
    page.padding = 0
    page.update() # Force initial window sync
    
    print("Main function started")
    
    # Container that will hold the current view
    content_container = ft.Container(expand=True)
    
    def show_dashboard():
        print("Showing Dashboard")
        content_container.content = DashboardView(page, navigate_to)
        page.update()
    
    def show_editor():
        print("Showing Editor")
        content_container.content = EditorView(page, navigate_to)
        page.update()
    
    def show_player():
        print("Showing Player")
        content_container.content = PlayerView(page, navigate_to)
        page.update()
    
    def navigate_to(route):
        if route == "/":
            show_dashboard()
        elif route == "/editor":
            show_editor()
        elif route == "/player":
            show_player()
    
    # Add the container to the page
    page.add(content_container)
    
    # Start with dashboard
    show_dashboard()
    print("App initialized")

if __name__ == "__main__":
    ft.run(main)