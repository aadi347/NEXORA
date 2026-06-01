import os
import random
# pyrefly: ignore [missing-import]
from faker import Faker
from config import settings

class DataGenerator:
    def __init__(self):
        self.fake = Faker('en_IN')  # Defaulting to India locale based on hints like PAN/GST/Aadhaar
        self.files_cache = self._scan_uploads()

    def _scan_uploads(self):
        available_files = {}
        if os.path.exists(settings.UPLOADS_DIR):
            for filename in os.listdir(settings.UPLOADS_DIR):
                filepath = os.path.join(settings.UPLOADS_DIR, filename)
                if os.path.isfile(filepath):
                    ext = filename.split('.')[-1].lower()
                    if ext not in available_files:
                        available_files[ext] = []
                    available_files[ext].append(filepath)
        return available_files

    def generate(self, data_type, field_hint=""):
        if data_type == 'email':
            return self.fake.email()
        elif data_type == 'phone':
            # Indian mobile number format starting with 9, 8, 7, 6
            return f"{random.choice([9, 8, 7, 6])}{self.fake.numerify('#########')}"
        elif data_type == 'company':
            return self.fake.company()
        elif data_type == 'name':
            return self.fake.name()
        elif data_type == 'first_name':
            return self.fake.first_name()
        elif data_type == 'last_name':
            return self.fake.last_name()
        elif data_type == 'url':
            return self.fake.url()
        elif data_type == 'pan':
            return self.fake.bothify('?????####?').upper()
        elif data_type == 'gst':
            return f"{self.fake.numerify('##')}{self.fake.bothify('?????####?').upper()}1Z{self.fake.bothify('?').upper()}"
        elif data_type == 'aadhaar':
            return self.fake.numerify('############')
        elif data_type == 'address':
            return self.fake.address().replace('\n', ', ')
        elif data_type == 'city':
            return self.fake.city()
        elif data_type == 'state':
            return self.fake.state()
        elif data_type == 'country':
            return self.fake.country()
        elif data_type == 'pincode':
            return self.fake.postcode()
        elif data_type == 'date':
            return self.fake.date_of_birth(minimum_age=18, maximum_age=65).strftime('%Y-%m-%d')
        elif data_type == 'number':
            return str(random.randint(1, 1000))
        elif data_type == 'paragraph':
            # Yup/JS validators don't set HTML minlength attributes, so DOM minLength is usually 0.
            # Always generate at least 200 chars to safely exceed any common minimum (e.g. 50, 100).
            min_len = max(200, field_hint.get('minLength', 0) if isinstance(field_hint, dict) else 0)
            max_len = field_hint.get('maxLength', 0) if isinstance(field_hint, dict) else 0

            text = self.fake.paragraph(nb_sentences=5)
            # Keep adding sentences until we reach the safe minimum
            while len(text) < min_len:
                text += ' ' + self.fake.sentence()
            # Trim to maxLength if the form sets one
            if max_len and len(text) > max_len:
                text = text[:max_len - 1].rstrip() + '.'
            return text
        elif data_type == 'file':
            # field_hint here is a dict for 'file' type — we stored file_hint on it in classifier
            if isinstance(field_hint, dict):
                return self._get_file_for_hint(field_hint.get('file_hint', 'pdf'))
            return self._get_file_for_hint(field_hint)
        elif data_type in ['radio', 'checkbox', 'select']:
            return "true" # Interaction handled in filler based on this pseudo-data
        else:
            return self.fake.word()

    def _get_file_for_hint(self, hint):
        hint_lower = hint.lower()
        target_ext = 'pdf'  # default

        # Detect image fields by keywords in hint
        if any(k in hint_lower for k in ['image', 'photo', 'profile', 'logo', 'picture', 'avatar', 'jpg', 'jpeg', 'png']):
            target_ext = 'jpg'

        # Try the preferred extension first
        if target_ext in self.files_cache and self.files_cache[target_ext]:
            return self.files_cache[target_ext][0]

        # Fallback: any file available
        for ext in self.files_cache:
            if self.files_cache[ext]:
                return self.files_cache[ext][0]

        return ""

    def process_fields(self, fields_metadata):
        for field in fields_metadata:
            hint = f"{field['name']} {field['id']} {field['label']} {field['placeholder']} {field['ariaLabel']}"
            # For file and paragraph fields, pass the full field dict so constraints are accessible
            if field['data_type'] in ('file', 'paragraph'):
                raw_data = self.generate(field['data_type'], field)
            else:
                raw_data = self.generate(field['data_type'], hint)
            # Ensure no newlines in data, as press_sequentially with \n acts like pressing Enter and submits forms!
            if isinstance(raw_data, str):
                field['generated_data'] = raw_data.replace('\n', ' ').strip()
            else:
                field['generated_data'] = raw_data
        return fields_metadata
