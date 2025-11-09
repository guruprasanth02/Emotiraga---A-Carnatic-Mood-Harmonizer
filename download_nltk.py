import nltk
import ssl

# This is sometimes needed to bypass certificate verification issues on Windows
try:
    _create_unverified_https_context = ssl._create_unverified_context
except AttributeError:
    pass
else:
    ssl._create_default_https_context = _create_unverified_https_context

print("Attempting to download NLTK resources...")

try:
    # List of required packages
    packages = ['punkt', 'wordnet', 'punkt_tab']
    for package in packages:
        print(f"Downloading '{package}'...")
        nltk.download(package)
    
    print("\nAll downloads completed successfully!")

except Exception as e:
    print(f"\nAn error occurred: {e}")
    print("Please check your internet connection and try again.")
    print("If the problem persists, you may need to manually delete the 'nltk_data' folder.")