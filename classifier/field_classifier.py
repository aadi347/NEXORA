import re

class FieldClassifier:
    def classify(self, fields_metadata):
        """
        Classifies each field and assigns a 'data_type' to it based on its metadata.
        """
        for field in fields_metadata:
            field['data_type'] = self._determine_type(field)
        return fields_metadata

    def _determine_type(self, field):
        text_hints = f"{field['name']} {field['id']} {field['label']} {field['placeholder']} {field['ariaLabel']}".lower()

        # Input Type based checks
        if field['type'] == 'custom_dropdown':
            return 'custom_dropdown'
        if field['type'] == 'email':
            return 'email'
        if field['type'] == 'tel':
            return 'phone'
        if field['type'] == 'url':
            return 'url'
        if field['type'] == 'date':
            return 'date'
        if field['type'] == 'number':
            return 'number'
        if field['type'] == 'file':
            # Store accept type on the field for the generator to use
            accept = field.get('accept', '')
            if any(k in accept.lower() for k in ['image', 'jpg', 'jpeg', 'png']):
                field['file_hint'] = 'image'
            else:
                field['file_hint'] = 'pdf'
            return 'file'
        if field['type'] in ['radio', 'checkbox']:
            return field['type']
            
        # Explicit tag checks
        if field['tagName'] == 'select':
            return 'select'
        if field['tagName'] == 'textarea' or field.get('rows', 0) > 2:
            return 'paragraph'

        # Keyword based checks in hints (prioritize long text keywords first)
        if re.search(
            r'\b(desc|description|bio|summary|notes|message|concept|detail|explain|about|content|body|reason|purpose|overview|profile)\b',
            text_hints
        ):
            return 'paragraph'

        if re.search(r'\b(email|e-mail)\b', text_hints):
            return 'email'
        if re.search(r'\b(phone|mobile|contact|tel|cell)\b', text_hints):
            return 'phone'
        if re.search(r'\b(company|business|organization|org)\b', text_hints):
            return 'company'
        if re.search(r'\b(first name|fname|given name)\b', text_hints):
            return 'first_name'
        if re.search(r'\b(last name|lname|surname)\b', text_hints):
            return 'last_name'
        if re.search(r'\b(name|full name)\b', text_hints):
            return 'name'
        if re.search(r'\b(url|website|site|link)\b', text_hints):
            return 'url'
        if re.search(r'\b(pan|pancard)\b', text_hints):
            return 'pan'
        if re.search(r'\b(gst|gstin)\b', text_hints):
            return 'gst'
        if re.search(r'\b(aadhaar|aadhar)\b', text_hints):
            return 'aadhaar'
        if re.search(r'\b(address|street|location)\b', text_hints):
            return 'address'
        if re.search(r'\b(city|town)\b', text_hints):
            return 'city'
        if re.search(r'\b(state|province)\b', text_hints):
            return 'state'
        if re.search(r'\b(country|nation)\b', text_hints):
            return 'country'
        if re.search(r'\b(zip|pin|pincode|postal)\b', text_hints):
            return 'pincode'
        if re.search(r'\b(date|dob)\b', text_hints):
            return 'date'

        # Default fallback
        return 'text'
