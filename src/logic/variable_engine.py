import re

class VariableEngine:
    @staticmethod
    def extract_variables(text: str) -> list[str]:
        """
        Scans text for {{variable_name}} patterns.
        Returns a list of unique variable names.
        """
        if not text:
            return []
        
        # Regex to find {{ content }}
        # \w+ matches alphanumeric characters and underscores
        pattern = r"\{\{\s*(\w+)\s*\}\}"
        matches = re.findall(pattern, text)
        
        # Return unique items only (set), sorted alphabetically
        return sorted(list(set(matches)))

    @staticmethod
    def compile_text(template: str, values: dict[str, str]) -> str:
        """
        Replaces {{key}} in template with values from the dictionary.
        """
        result = template
        for key, value in values.items():
            # Replace {{key}} or {{ key }} with the value
            # We use a compiled regex for safety to ensure we match the specific key
            pattern = r"\{\{\s*" + re.escape(key) + r"\s*\}\}"
            result = re.sub(pattern, value, result)
        
        return result

# --- Test Block (Run this file directly to test) ---
if __name__ == "__main__":
    sample = "Write a {{tone}} email about {{product}}."
    vars = VariableEngine.extract_variables(sample)
    print(f"Found variables: {vars}") # Should print ['product', 'tone']
    
    compiled = VariableEngine.compile_text(sample, {"tone": "angry", "product": "toasters"})
    print(f"Result: {compiled}")