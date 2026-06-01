class FormScanner:
    def __init__(self, page):
        self.page = page

    def scan(self):
        """
        Scans the DOM for standard form input elements and returns a list of dictionaries 
        containing their metadata.
        """
        try:
            self.page.wait_for_selector('input, textarea, select', state='attached', timeout=5000)
            self.page.wait_for_timeout(1000) # Give it an extra second after they appear
        except Exception:
            pass # Timeout, we will just proceed and return 0 fields

        script = """
        () => {
            const fields = [];
            let fieldIndex = 0;
            
            // 1. Find standard inputs, textareas, selects, and ALL file inputs (even hidden ones)
            const elements = document.querySelectorAll('input, textarea, select');
            elements.forEach((el) => {
                // Skip explicitly hidden inputs EXCEPT file inputs
                if (el.type === 'hidden') return;
                // Skip disabled inputs as they can't be filled
                if (el.disabled) return;

                // Ensure the element is actually visible in the DOM (ignores hidden modals/tabs)
                const rect = el.getBoundingClientRect();
                if (rect.width === 0 && rect.height === 0 && el.type !== 'file') return;

                let labelText = '';
                if (el.id) {
                    const label = document.querySelector(`label[for="${el.id}"]`);
                    if (label) labelText = label.innerText;
                }
                if (!labelText && el.closest('label')) {
                    labelText = el.closest('label').innerText;
                }
                // Fallback: look at previous sibling or parent's previous sibling
                if (!labelText && el.parentElement && el.parentElement.previousElementSibling?.tagName === 'LABEL') {
                    labelText = el.parentElement.previousElementSibling.innerText;
                }

                fields.push({
                    index: fieldIndex++,
                    tagName: el.tagName.toLowerCase(),
                    type: el.type || '',
                    name: el.name || '',
                    id: el.id || '',
                    placeholder: el.placeholder || '',
                    ariaLabel: el.getAttribute('aria-label') || '',
                    accept: el.getAttribute('accept') || '',
                    minLength: el.minLength > 0 ? el.minLength : 0,
                    maxLength: el.maxLength > 0 ? el.maxLength : 0,
                    rows: el.rows || 0,
                    label: labelText.trim(),
                    required: el.required || false,
                    value: el.value || '',
                });
            });

            // 2. Find Custom Dropdowns (labels whose containers only have a button, no standard input)
            const labels = document.querySelectorAll('label');
            labels.forEach((label) => {
                const rect = label.getBoundingClientRect();
                if (rect.width === 0 && rect.height === 0) return; // Skip hidden labels

                const container = label.parentElement;
                if (!container) return;
                
                // If there's an input/textarea/select in this container, we already got it
                const hasInput = container.querySelector('input:not([type="hidden"]), textarea, select');
                if (!hasInput) {
                    // Check if it has a button acting as a dropdown
                    const button = container.querySelector('button');
                    if (button) {
                        fields.push({
                            index: fieldIndex++,
                            tagName: 'button',
                            type: 'custom_dropdown',
                            name: label.innerText.trim(), // Use label as an identifier
                            id: button.id || '',
                            placeholder: button.innerText.trim(),
                            ariaLabel: button.getAttribute('aria-label') || '',
                            label: label.innerText.trim(),
                            required: label.innerText.includes('*'),
                            value: '',
                            locator_str: `label:has-text("${label.innerText.replace('*', '').trim()}") + * button, label:has-text("${label.innerText.replace('*', '').trim()}") ~ * button` // Playwright specific locator hint
                        });
                    }
                }
            });

            return fields;
        }
        """
        fields_metadata = self.page.evaluate(script)
        
        # Build Playwright locators for each field.
        # IMPORTANT: Do NOT overwrite locator_str if it was already set by JS (e.g., custom_dropdown).
        for field in fields_metadata:
            # Skip if locator was already set by the JS scanner (e.g., custom_dropdown)
            if 'locator_str' in field and field['locator_str']:
                continue
            
            # For standard elements, prefer id, then name, then placeholder
            if field['id']:
                field['locator_str'] = f"#{field['id']}"
            elif field['name'] and "'" not in field['name'] and '"' not in field['name']:
                field['locator_str'] = f"{field['tagName']}[name='{field['name']}']"
            elif field['placeholder'] and "'" not in field['placeholder'] and '"' not in field['placeholder']:
                field['locator_str'] = f"{field['tagName']}[placeholder='{field['placeholder']}']"
            else:
                field['locator_str'] = None  # Will rely on nth-index fallback in filler
                
        return fields_metadata
