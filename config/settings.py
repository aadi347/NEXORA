import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UPLOADS_DIR = os.path.join(BASE_DIR, 'uploads')
REPORTS_DIR = os.path.join(BASE_DIR, 'reports')
SCREENSHOTS_DIR = os.path.join(REPORTS_DIR, 'screenshots')

# Ensure directories exist
os.makedirs(UPLOADS_DIR, exist_ok=True)
os.makedirs(REPORTS_DIR, exist_ok=True)
os.makedirs(SCREENSHOTS_DIR, exist_ok=True)

# Playwright settings
HEADLESS = False  # Set to True if you don't want to see the browser
BROWSER_TIMEOUT = 10000  # 10 seconds timeout for operations

# Dummy Files mapping
DUMMY_FILES = {
    'image': 'profile.jpg',
    'pdf': 'resume.pdf',
    'pan': 'pan.pdf',
    'aadhaar': 'aadhaar.pdf',
    'license': 'business-license.pdf',
    'default': 'dummy.txt'
}
