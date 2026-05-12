
import sys
import os

print(f"Python: {sys.version}")

try:
    import torch
    print(f"✅ torch: {torch.__version__}")
except ImportError:
    print("❌ torch: Not installed")

try:
    import spacy
    print(f"✅ spacy: {spacy.__version__}")
    try:
        nlp = spacy.load("en_core_web_sm")
        print("✅ spacy model: en_core_web_sm loaded")
    except Exception as e:
        print(f"❌ spacy model: {e}")
except ImportError:
    print("❌ spacy: Not installed")

try:
    import nltk
    print(f"✅ nltk: {nltk.__version__}")
    try:
        nltk.data.find('tokenizers/punkt')
        print("✅ nltk data: punkt found")
    except LookupError:
        print("❌ nltk data: punkt missing")
except ImportError:
    print("❌ nltk: Not installed")

try:
    import tf_keras
    print(f"✅ tf-keras: {tf_keras.__version__}")
except ImportError:
    print("❌ tf-keras: Not installed")
