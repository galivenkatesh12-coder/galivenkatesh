import os
from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings
from langchain_core.documents import Document

# Load environment variables
load_dotenv()

def ingest_data():
    print("Initializing Ollama Embeddings...")
    
    # Using Ollama for embeddings (compatible with Llama 3.2:3b)
    embeddings = OllamaEmbeddings(
        model="llama3.2:3b",
        base_url="http://localhost:11434"  # Default Ollama URL
    )

    # Knowledge Base
    raw_knowledge = [
        # --------------------------- BILLING ---------------------------
        {"content": "To update your billing information, go to the Settings page and select Payment Methods.", "category": "Billing"},
        {"content": "We accept Visa, Mastercard, American Express, PayPal, and NetBanking.", "category": "Billing"},
        {"content": "Refunds are processed within 5–7 business days to the original payment method.", "category": "Billing"},
        {"content": "Billing disputes must be raised within 30 days of the transaction.", "category": "Billing"},
        {"content": "You can download your monthly invoice from the Billing → Invoices section.", "category": "Billing"},
        {"content": "Tax will be applied based on your region and local government rules.", "category": "Billing"},
        {"content": "To change your billing cycle, go to Subscription → Manage Plan.", "category": "Billing"},
        {"content": "Billing-related queries can be emailed to billing@example.com.", "category": "Billing"},
        {"content": "Monthly subscriptions renew automatically on the same date each month.", "category": "Billing"},
        {"content": "Yearly plans offer a 20% discount compared to monthly billing.", "category": "Billing"},

        # --------------------------- TECHNICAL ---------------------------
        {"content": "If your device screen is black, force restart by holding the power button for 10 seconds.", "category": "Technical"},
        {"content": "To factory reset your device, press Volume Down + Power until the logo appears.", "category": "Technical"},
        {"content": "Battery life lasts around 24 hours with normal usage patterns.", "category": "Technical"},
        {"content": "If your system is slow, try clearing your browser cache and cookies.", "category": "Technical"},
        {"content": "For connection issues, restart your router and switch to a 5 GHz network if available.", "category": "Technical"},
        {"content": "The app requires at least 4 GB RAM and a 2.0 GHz processor for smooth performance.", "category": "Technical"},
        {"content": "If the application crashes repeatedly, reinstall it and update to the latest version.", "category": "Technical"},
        {"content": "To reduce overheating, close background apps and keep the device in a cool environment.", "category": "Technical"},
        {"content": "If audio is not working, check your device permissions and ensure microphone access is enabled.", "category": "Technical"},
        {"content": "To upgrade firmware, go to Settings → Device Update and follow instructions.", "category": "Technical"},
        {"content": "If Bluetooth fails to pair, forget the device and pair again from scratch.", "category": "Technical"},
        {"content": "For WiFi issues, try forgetting the network and reconnecting with the password.", "category": "Technical"},
        {"content": "Screen flickering can often be fixed by updating graphics drivers.", "category": "Technical"},
        {"content": "If touch screen is unresponsive, clean the screen and restart the device.", "category": "Technical"},

        # --------------------------- GENERAL ---------------------------
        {"content": "Support hours are Monday to Friday, 9 AM to 5 PM EST.", "category": "General"},
        {"content": "You can contact support via email at support@example.com or phone at 1-800-555-0199.", "category": "General"},
        {"content": "Our main office is located at 123 Tech Blvd, Innovation City.", "category": "General"},
        {"content": "We provide 24/7 chatbot assistance for basic queries.", "category": "General"},
        {"content": "Our products come with a 1-year limited warranty.", "category": "General"},
        {"content": "We ship products within 2–3 business days after order confirmation.", "category": "General"},
        {"content": "You can track your order from the Orders → Track Shipment menu.", "category": "General"},
        {"content": "Live chat is available during working hours for priority customers.", "category": "General"},
        {"content": "Return policy allows returns within 30 days of purchase.", "category": "General"},
        {"content": "Free shipping is available on orders above $50.", "category": "General"},
        {"content": "Product demonstrations are available every Tuesday at 2 PM.", "category": "General"},
        {"content": "We offer enterprise solutions with custom pricing for businesses.", "category": "General"},

        # --------------------------- ACCOUNT ---------------------------
        {"content": "To reset your password, click on Forgot Password at the login screen.", "category": "Account"},
        {"content": "You can update your profile information in Settings → Account Info.", "category": "Account"},
        {"content": "If your account is locked, wait 15 minutes or contact support for unlocking.", "category": "Account"},
        {"content": "To delete your account permanently, request deletion from Settings → Privacy.", "category": "Account"},
        {"content": "You can enable email notifications from Settings → Notifications.", "category": "Account"},
        {"content": "Two-factor authentication can be enabled from Settings → Security.", "category": "Account"},
        {"content": "Your account activity logs can be viewed from Settings → Activity Log.", "category": "Account"},
        {"content": "You can link multiple devices to your account from the Devices section.", "category": "Account"},
        {"content": "Username changes are allowed once every 90 days.", "category": "Account"},
        {"content": "Profile pictures must be under 5MB in size.", "category": "Account"},

        # --------------------------- SECURITY ---------------------------
        {"content": "Two-factor authentication increases account security by requiring a verification code.", "category": "Security"},
        {"content": "Never share your OTP or password with anyone, including support staff.", "category": "Security"},
        {"content": "We use 256-bit encryption for data transmission.", "category": "Security"},
        {"content": "To check login history, open Settings → Security → Login Activity.", "category": "Security"},
        {"content": "If you detect unusual activity, change your password immediately.", "category": "Security"},
        {"content": "Suspicious login alerts are sent to your registered email.", "category": "Security"},
        {"content": "Session timeouts occur after 30 minutes of inactivity.", "category": "Security"},
        {"content": "API keys should be rotated every 90 days for security.", "category": "Security"},

        # --------------------------- PRODUCT ---------------------------
        {"content": "Our latest model supports 5G connectivity and ultra-fast performance.", "category": "Product"},
        {"content": "The device camera includes AI enhancements for low-light photography.", "category": "Product"},
        {"content": "We offer accessories such as cases, cables, and wireless chargers.", "category": "Product"},
        {"content": "The software updates automatically every week when connected to WiFi.", "category": "Product"},
        {"content": "The product is water-resistant with an IP67 rating.", "category": "Product"},
        {"content": "The display supports 120 Hz refresh rate for smooth animations.", "category": "Product"},
        {"content": "Battery capacity is 5000mAh with fast charging support.", "category": "Product"},
        {"content": "Storage options include 128GB, 256GB, and 512GB variants.", "category": "Product"},
        {"content": "The device supports wireless charging up to 15W.", "category": "Product"},
        {"content": "Comes with a 2-year manufacturer warranty.", "category": "Product"},

        # --------------------------- TROUBLESHOOTING ---------------------------
        {"content": "If the app doesn't load, check your internet connection and restart the app.", "category": "Troubleshooting"},
        {"content": "Clear app storage if features are not working properly.", "category": "Troubleshooting"},
        {"content": "If notifications are missing, ensure they are enabled in system settings.", "category": "Troubleshooting"},
        {"content": "Restart your device after major updates to ensure smooth operation.", "category": "Troubleshooting"},
        {"content": "If downloads fail, check storage space and network stability.", "category": "Troubleshooting"},
        {"content": "If QR code scanning fails, clean your camera lens and increase brightness.", "category": "Troubleshooting"},
        {"content": "For GPS issues, ensure location services are enabled on your device.", "category": "Troubleshooting"},
        {"content": "If printing fails, check printer connectivity and driver installation.", "category": "Troubleshooting"},
        {"content": "For email sync problems, verify server settings and credentials.", "category": "Troubleshooting"},
        {"content": "If backup fails, ensure you have enough cloud storage space.", "category": "Troubleshooting"},
    ]

    docs = []
    for item in raw_knowledge:
        doc = Document(page_content=item["content"], metadata={"category": item["category"]})
        docs.append(doc)

    print(f"Created {len(docs)} documents.")

    # Ingest into Chroma
    persist_directory = "./chroma_db"
    
    # Optional: Clear existing database (uncomment if you want fresh start)
    # import shutil
    # if os.path.exists(persist_directory):
    #     shutil.rmtree(persist_directory)
    #     print("Cleared existing ChromaDB.")
    
    print("Ingesting documents into ChromaDB...")
    
    try:
        # Process in smaller batches to avoid memory issues
        batch_size = 20
        all_docs = []
        
        for i in range(0, len(docs), batch_size):
            batch = docs[i:i + batch_size]
            print(f"Processing batch {i//batch_size + 1}/{(len(docs)+batch_size-1)//batch_size}...")
            
            vectorstore = Chroma.from_documents(
                documents=batch,
                embedding=embeddings,
                persist_directory=persist_directory,
                collection_name="customer_support_kb",
                collection_metadata={"hnsw:space": "cosine"}
            )
            all_docs.extend(batch)
        
        print(f"Successfully ingested {len(all_docs)} documents into ChromaDB.")
        
        # Verify ingestion
        print("\nVerifying ingestion with test queries...")
        
        # Test retrieval
        test_queries = [
            "How do I reset my password?",
            "What payment methods do you accept?",
            "My device screen is black, what should I do?"
        ]
        
        for query in test_queries:
            print(f"\nTest query: '{query}'")
            results = vectorstore.similarity_search(query, k=2)
            for i, r in enumerate(results):
                print(f"  Result {i+1}: {r.page_content[:100]}...")
                
    except Exception as e:
        print(f"Error during ingestion: {e}")
        print("\nTroubleshooting tips:")
        print("1. Make sure Ollama is running: 'ollama serve' or 'ollama run llama3.2:3b'")
        print("2. Check if port 11434 is accessible")
        print("3. Verify the model is downloaded: 'ollama list'")
        print("4. Try using a smaller batch size")

if __name__ == "__main__":
    # Check if Ollama is available
    try:
        import requests
        response = requests.get("http://localhost:11434/api/tags")
        if response.status_code == 200:
            print("Ollama server is running.")
            models = response.json().get("models", [])
            if any("llama3.2:3b" in m.get("name", "") for m in models):
                print("Llama 3.2:3b model is available.")
                ingest_data()
            else:
                print("Error: Llama 3.2:3b model not found in Ollama.")
                print("Please run: ollama pull llama3.2:3b")
        else:
            print("Error: Ollama server not responding on http://localhost:11434")
            print("Please start Ollama: ollama serve")
    except requests.ConnectionError:
        print("Error: Cannot connect to Ollama server.")
        print("Please ensure Ollama is installed and running.")
        print("Visit https://ollama.ai/ for installation instructions.")