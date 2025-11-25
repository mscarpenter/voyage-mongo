#!/usr/bin/env python3
"""
Quick test script to verify installation and basic functionality.
"""
import sys
from pathlib import Path

def test_imports():
    """Test if all required packages are installed."""
    print("🧪 Testing imports...")
    
    required_packages = [
        ('pymongo', 'PyMongo'),
        ('voyageai', 'Voyage AI'),
        ('fitz', 'PyMuPDF'),
        ('tiktoken', 'TikToken'),
        ('numpy', 'NumPy'),
        ('pandas', 'Pandas'),
        ('matplotlib', 'Matplotlib'),
        ('seaborn', 'Seaborn'),
        ('tqdm', 'TQDM'),
        ('dotenv', 'Python-dotenv')
    ]
    
    failed = []
    for package, name in required_packages:
        try:
            __import__(package)
            print(f"  ✅ {name}")
        except ImportError:
            print(f"  ❌ {name} - NOT INSTALLED")
            failed.append(name)
    
    if failed:
        print(f"\n❌ Missing packages: {', '.join(failed)}")
        print("Run: pip install -r requirements.txt")
        return False
    
    print("\n✅ All packages installed!")
    return True


def test_environment():
    """Test environment configuration."""
    print("\n🧪 Testing environment...")
    
    from dotenv import load_dotenv
    import os
    
    load_dotenv()
    
    api_key = os.getenv('VOYAGE_API_KEY')
    if api_key and 'your_' not in api_key:
        print(f"  ✅ Voyage AI API Key configured")
    else:
        print(f"  ⚠️  Voyage AI API Key not configured (required for embeddings)")
        return False
    
    mongodb_uri = os.getenv('MONGODB_URI')
    if mongodb_uri and 'your_' not in mongodb_uri:
        print(f"  ✅ MongoDB URI configured")
    else:
        print(f"  ⚠️  MongoDB URI not configured (will use in-memory fallback)")
    
    return True


def test_data():
    """Test if data files exist."""
    print("\n🧪 Testing data files...")
    
    # Check PDF
    pdf_path = Path("data/pdfs/spring-boot-reference.pdf")
    if pdf_path.exists():
        size_mb = pdf_path.stat().st_size / (1024 * 1024)
        print(f"  ✅ PDF found: {size_mb:.1f} MB")
    else:
        print(f"  ❌ PDF not found: {pdf_path}")
        print("     Download from: https://docs.spring.io/spring-boot/docs/3.2.5/reference/pdf/spring-boot-reference.pdf")
        return False
    
    # Check queries
    queries_path = Path("data/queries.json")
    if queries_path.exists():
        import json
        with open(queries_path) as f:
            data = json.load(f)
        print(f"  ✅ Queries found: {len(data['queries'])} queries")
    else:
        print(f"  ❌ Queries not found: {queries_path}")
        return False
    
    # Check golden chunks (optional)
    golden_path = Path("data/golden_chunks.json")
    if golden_path.exists():
        with open(golden_path) as f:
            data = json.load(f)
        print(f"  ✅ Golden chunks found: {len(data.get('golden_chunks', {}))} mappings")
    else:
        print(f"  ⚠️  Golden chunks not found (run find_golden_chunks.py first)")
    
    return True


def test_modules():
    """Test if custom modules can be imported."""
    print("\n🧪 Testing custom modules...")
    
    sys.path.insert(0, str(Path(__file__).parent / 'src'))
    
    modules = [
        ('data_pipeline', 'Data Pipeline'),
        ('rag_implementations', 'RAG Implementations'),
        ('evaluation', 'Evaluation'),
        ('visualization', 'Visualization')
    ]
    
    failed = []
    for module, name in modules:
        try:
            __import__(module)
            print(f"  ✅ {name}")
        except ImportError as e:
            print(f"  ❌ {name} - {e}")
            failed.append(name)
    
    if failed:
        print(f"\n❌ Failed to import: {', '.join(failed)}")
        return False
    
    print("\n✅ All modules imported successfully!")
    return True


def test_pdf_loading():
    """Test PDF loading functionality."""
    print("\n🧪 Testing PDF loading...")
    
    try:
        sys.path.insert(0, str(Path(__file__).parent / 'src'))
        from data_pipeline import PDFLoader
        
        loader = PDFLoader()
        docs = loader.load_directory("data/pdfs")
        
        print(f"  ✅ Loaded {len(docs)} document(s)")
        for doc in docs:
            print(f"     - {doc.doc_id}: {len(doc.pages)} pages")
        
        return True
    except Exception as e:
        print(f"  ❌ PDF loading failed: {e}")
        return False


def main():
    """Run all tests."""
    print("\n" + "="*60)
    print("🏟️  RAG ARENA - Installation Test")
    print("="*60)
    
    tests = [
        ("Imports", test_imports),
        ("Environment", test_environment),
        ("Data Files", test_data),
        ("Custom Modules", test_modules),
        ("PDF Loading", test_pdf_loading)
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n❌ {name} test crashed: {e}")
            results.append((name, False))
    
    # Summary
    print("\n" + "="*60)
    print("📊 TEST SUMMARY")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {status} - {name}")
    
    print(f"\n{'='*60}")
    print(f"Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! You're ready to run the benchmark!")
        print("\nNext steps:")
        print("  1. python find_golden_chunks.py --interactive")
        print("  2. python run_arena.py")
        return 0
    else:
        print("\n⚠️  Some tests failed. Please fix the issues above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
