from datetime import datetime
import pytz

def is_market_open():
    ist = pytz.timezone('Asia/Kolkata')
    now = datetime.now(ist)
    if now.weekday() >= 5:
        return False
    return 9 <= now.hour < 15 or (now.hour == 15 and now.minute <= 30)
