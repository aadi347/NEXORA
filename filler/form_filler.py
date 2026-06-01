import time

class FormFiller:
    def __init__(self, page):
        self.page = page

    def fill(self, fields_metadata):
        results = {
            'total': len(fields_metadata),
            'success': 0,
            'failed': 0,
            'details': []
        }

        for i, field in enumerate(fields_metadata):
            try:
                locator = self._get_locator(field, i)
                if not locator:
                    raise Exception("Could not build a robust locator for the field.")
                
                d_type = field['data_type']
                data = field.get('generated_data', '')

                # Check if visible/enabled, EXCEPT for file inputs which are often hidden behind custom UI
                if d_type != 'file':
                    if not locator.is_visible(timeout=1000) or not locator.is_enabled(timeout=1000):
                        raise Exception("Field is not visible or enabled.")

                if d_type in ['radio', 'checkbox']:
                    locator.check()
                elif d_type == 'select':
                    # Select the second option if possible (index 1), assuming index 0 is placeholder
                    options = locator.locator('option').all()
                    if len(options) > 1:
                        value_to_select = options[-1].get_attribute('value')
                        if value_to_select:
                            locator.select_option(value=value_to_select)
                        else:
                            locator.select_option(index=len(options)-1)
                    else:
                        locator.select_option(index=0)
                elif d_type == 'custom_dropdown':
                    locator.click()
                    self.page.wait_for_timeout(600)  # Wait for CSS opacity/scale transition (300ms)

                    # DOM structure of CustomDropdown:
                    # div.relative
                    #   button  <-- locator is HERE
                    #   div (absolute z-[100])  <-- options panel (following-sibling of button)
                    #     div.cursor-pointer    <-- each option
                    #
                    # We use following-sibling::div to get the options panel,
                    # then find child divs that are NOT pointer-events-none (i.e., the panel is open)
                    options_panel = locator.locator('xpath=following-sibling::div[1]')

                    # Wait for the panel to be visible (opacity transition completes)
                    try:
                        options_panel.wait_for(state='visible', timeout=2000)
                    except Exception:
                        pass  # proceed anyway

                    # Get all option divs inside the panel
                    option_divs = options_panel.locator('div[class*="cursor-pointer"]')
                    count = option_divs.count()

                    if count > 0:
                        # Pick a middle option to avoid defaults/placeholders
                        pick = max(0, count // 2)
                        option_divs.nth(pick).click(force=True)
                    else:
                        raise Exception("Custom dropdown: options panel opened but no option divs found.")
                elif d_type == 'file':
                    if data:
                        locator.set_input_files(data)
                elif d_type == 'date':
                    # Dates can be tricky. Some standard date inputs accept fill, some need sequences.
                    locator.fill(data)
                    locator.blur()
                else:
                    # React friendly typing
                    locator.click()
                    # Clear existing value safely
                    locator.fill("")
                    # Press sequentially for React onChange/onBlur handlers
                    locator.press_sequentially(data, delay=10)
                    locator.blur()

                results['success'] += 1
                results['details'].append({"field": field['name'] or field['id'] or field['label'], "status": "success"})
            except Exception as e:
                results['failed'] += 1
                results['details'].append({"field": field['name'] or field['id'] or field['label'], "status": "failed", "error": str(e)})

        return results

    def _get_locator(self, field, index):
        # Prefer specific locators built during scanning
        locator_str = field.get('locator_str')
        if locator_str:
            # For custom_dropdown, locator_str may be a CSS comma-list (fallback chains)
            loc = self.page.locator(locator_str)
            count = loc.count()
            if count == 1:
                return loc
            elif count > 1:
                return loc.first

        # For custom_dropdown type with no working locator, we can't safely fall back to nth
        # because that would match unrelated buttons in the sidebar/nav.
        if field.get('data_type') == 'custom_dropdown':
            raise Exception("Custom dropdown: no reliable locator found. Skipping to avoid clicking wrong button.")
                
        # Fallback 1: use name attribute (safe, no special chars)
        name = field.get('name', '')
        if name and "'" not in name and '"' not in name:
            loc = self.page.locator(f"{field['tagName']}[name='{name}']")
            if loc.count() > 0: return loc.first
            
        # Fallback 2: use id
        id_ = field.get('id', '')
        if id_:
            loc = self.page.locator(f"#{id_}")
            if loc.count() > 0: return loc.first
            
        # Fallback 3: nth-index ONLY for known form input/textarea/select elements, not buttons
        tag = field.get('tagName', '')
        if tag in ('input', 'textarea', 'select'):
            loc = self.page.locator(tag).nth(field['index'])
            return loc

        raise Exception(f"Could not build a safe locator for field: {field.get('name') or field.get('label') or '(unknown)'}")
