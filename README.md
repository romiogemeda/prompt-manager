# Prompt Manager

A modern, desktop application for managing and organizing AI prompts with support for dynamic variable substitution. Built with Python and Flet.

## ✨ Features

- 📝 **Create & Edit Prompts** - Distraction-free editor for crafting prompts
- 🏷️ **Tag Organization** - Categorize prompts with multiple tags for easy filtering
- 🔄 **Dynamic Variables** - Use `{{variable}}` syntax for customizable prompt templates
- 🎯 **Prompt Runner** - Interactive player to fill variables and execute prompts
- 🔍 **Search & Filter** - Quick search and tag-based filtering
- 📦 **Sample Prompts** - Includes ready-to-use examples (dynamic & static)
- 💾 **SQLite Database** - Lightweight local storage with no external dependencies

## 🚀 Getting Started

### Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

### Installation

1. **Clone the repository**

   ```bash
   git clone https://github.com/[your-username]/prompt-manager.git
   cd prompt-manager
   ```

2. **Create a virtual environment** (recommended)

   ```bash
   python -m venv venv

   # On Windows:
   venv\Scripts\activate

   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```bash
   python main.py
   ```

## 📖 Usage

### Creating Prompts

1. Click the **"+ New Prompt"** button in the dashboard
2. Enter a title for your prompt
3. Add tags (comma-separated) for organization
4. Write your prompt content
   - Use `{{variable_name}}` for dynamic placeholders
   - Regular text for static prompts
5. Click **"Save Prompt"**

### Using Dynamic Variables

Dynamic prompts support variable substitution using double curly braces:

```
Subject: Introduction from {{sender_name}}

Dear {{recipient_name}},

I hope this email finds you well. My name is {{sender_name}},
and I'm reaching out regarding {{purpose}}.
```

When you run this prompt, you'll be prompted to fill in each variable.

### Running Prompts

1. Click the **"Run"** button on any prompt card
2. Fill in the variable values (if any)
3. Click **"Run Prompt"** to see the final output
4. Copy the generated text for use

### Organizing with Tags

- Add multiple tags to each prompt (e.g., `email`, `business`, `template`)
- Click on tags in the sidebar to filter prompts
- Tags help you quickly find related prompts

## 🎨 Sample Prompts

The application comes with two sample prompts to get you started:

1. **Email Introduction Generator** (Dynamic)
   - Professional email template with customizable fields
   - Variables: sender_name, recipient_name, purpose, company_name, etc.

2. **Code Review Checklist** (Static)
   - Comprehensive checklist for reviewing code
   - No variables - ready to use as-is

## 🛠️ Tech Stack

- **[Flet](https://flet.dev/)** - Modern Python framework for building desktop apps
- **SQLite** - Lightweight embedded database
- **Python 3.x** - Core programming language

## 📁 Project Structure

```
PromptManager/
├── main.py                 # Application entry point
├── requirements.txt        # Python dependencies
├── prompts.db             # SQLite database (auto-created)
├── src/
│   ├── data/
│   │   └── db_manager.py  # Database operations
│   ├── logic/
│   │   ├── state.py       # Application state management
│   │   └── variable_engine.py  # Variable extraction & substitution
│   └── ui/
│       ├── app_layout.py  # Main UI layout
│       ├── components/
│       │   └── prompt_card.py  # Prompt card component
│       └── views/
│           ├── dashboard.py    # Library view
│           ├── editor.py       # Create/Edit view
│           └── player.py       # Prompt runner view
└── test_cleanup.py        # Database cleanup utility
```

## 🔧 Development

### Running Tests

```bash
# Test database cleanup functionality
python test_cleanup.py
```

### Database Schema

The application uses three main tables:

- **prompts** - Stores prompt title, content, and metadata
- **tags** - Unique tag names
- **prompt_tags** - Many-to-many relationship between prompts and tags

## 🤝 Contributing

Contributions are welcome! Feel free to:

- Report bugs
- Suggest new features
- Submit pull requests

## 📝 License

This project is open source and available under the [MIT License](LICENSE).

## 🙏 Acknowledgments

- Built with [Flet](https://flet.dev/) - An amazing Python framework for beautiful UIs
- Inspired by the need for better prompt management in AI workflows

---

**Made with ❤️ for the AI community**
