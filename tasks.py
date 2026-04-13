from celery import Celery
from config import Config
from models import SessionLocal, ProductData, init_db
from datetime import datetime

# Initialize the Celery application
celery_app = Celery("tasks", broker=Config.CELERY_BROKER_URL)
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
)

# Ensure database tables exist before worker starts processing
init_db()

def clean_data(data):
    """
    Data Preprocessing:
    - Validation: Ensure required fields exist
    - Cleaning/Transformation: Convert string price to int, string timestamp to datetime
    """
    if "product" not in data or "price" not in data or "timestamp" not in data:
        raise ValueError("Missing required fields")
    
    # Transformation
    cleaned = {
        "product": str(data["product"]).strip()
    }
    
    # Clean price (remove any currency symbols if present, just keep digits/int)
    price_val = data["price"]
    if isinstance(price_val, str):
        # Extract digits
        price_val = ''.join(filter(str.isdigit, price_val))
    cleaned["price"] = int(price_val)
    
    # Convert timestamp to datetime object
    try:
        cleaned["timestamp"] = datetime.strptime(data["timestamp"], "%Y-%m-%d")
    except ValueError:
        # Fallback if format is not strict "YYYY-MM-DD"
        cleaned["timestamp"] = datetime.utcnow()
        
    return cleaned

@celery_app.task(bind=True)
def process_data_task(self, raw_data):
    """
    Celery task that processes incoming scraped data and stores it in PostgreSQL.
    """
    print(f"Received data: {raw_data}")
    db = SessionLocal()
    try:
        # 1. Clean and transform data
        cleaned_data = clean_data(raw_data)
        
        # 2. Check for duplicates based on product and timestamp (Deduplication)
        existing = db.query(ProductData).filter(
            ProductData.product == cleaned_data["product"],
            ProductData.timestamp == cleaned_data["timestamp"]
        ).first()

        if not existing:
            # 3. Store data
            new_record = ProductData(
                product=cleaned_data["product"],
                price=cleaned_data["price"],
                timestamp=cleaned_data["timestamp"]
            )
            db.add(new_record)
            db.commit()
            print(f"Successfully processed and stored: {cleaned_data['product']}")
            return {"status": "stored", "product": cleaned_data["product"]}
        else:
            print(f"Skipped duplicate record: {cleaned_data['product']} for date {cleaned_data['timestamp']}")
            return {"status": "skipped", "product": cleaned_data["product"], "reason": "duplicate"}
            
    except Exception as e:
        print(f"Error processing data: {e}")
        db.rollback()
        raise e
    finally:
        db.close()
