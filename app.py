import sys
import json
import time
import os
from browser.browser_manager import BrowserManager
from scanner.form_scanner import FormScanner
from classifier.field_classifier import FieldClassifier
from generators.data_generator import DataGenerator
from filler.form_filler import FormFiller
from config import settings

def main():
    print("🚀 NEXORA - Smart Autofill Testing Tool")
    print("-" * 40)
    
    url = input("Enter the URL to test (e.g., http://localhost:5173/form): ").strip()
    if not url:
        print("❌ Error: No URL provided.")
        sys.exit(1)
        
    start_time = None
    
    bm = BrowserManager()
    try:
        print("🌐 Launching browser and navigating to URL...")
        page = bm.start()
        page = bm.navigate(url)
        
        print()
        print("⏳ The browser is now open. You can:")
        print("   • Open a modal (e.g., click '+ Add Product')")
        print("   • Navigate to a different tab or page")
        print("   • Do anything you need to get the form on screen")
        print()
        input("👉 Press ENTER here when the form is visible and ready to fill...")
        print()
        
        start_time = time.time()
        
        print("🔍 Scanning form fields...")
        scanner = FormScanner(page)
        fields = scanner.scan()
        print(f"   Detected {len(fields)} fields.")
        
        if not fields:
            print("⚠️ No input fields detected on the page.")
            sys.exit(0)
        
        print("🧠 Classifying fields...")
        classifier = FieldClassifier()
        fields = classifier.classify(fields)
        
        print("🎲 Generating dummy data...")
        generator = DataGenerator()
        fields = generator.process_fields(fields)
        
        print("✍️  Filling the form...")
        filler = FormFiller(page)
        fill_results = filler.fill(fields)
        
        print("📸 Capturing screenshot...")
        screenshot_path = bm.take_screenshot()
        
        execution_time = time.time() - start_time
        
        # Report generation
        report = {
            "url": url,
            "execution_time_seconds": round(execution_time, 2),
            "field_count": fill_results['total'],
            "filled_successfully": fill_results['success'],
            "failed": fill_results['failed'],
            "screenshot_path": screenshot_path,
            "field_details": fill_results['details']
        }
        
        report_path = os.path.join(settings.REPORTS_DIR, f"report_{int(time.time())}.json")
        with open(report_path, "w") as f:
            json.dump(report, f, indent=4)
            
        print("\n✅ Execution Complete")
        print("-" * 40)
        print(f"Field Count: {report['field_count']}")
        print(f"Filled Successfully: {report['filled_successfully']}")
        print(f"Failed: {report['failed']}")
        print(f"Execution Time: {report['execution_time_seconds']} seconds")
        print(f"Screenshot Saved: Yes ({screenshot_path})")
        print(f"Report Saved: {report_path}")
        
    except Exception as e:
        print(f"❌ Error during execution: {e}")
    finally:
        bm.stop()

if __name__ == "__main__":
    main()
