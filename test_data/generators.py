import random
import uuid

PRODUCTS = [
    {
        "product_name": "Seimens",
        "meta_tag_title": "mobile",
        "description": "test111",
        "model": "A35",
    },
    {
        "product_name": "Nokia",
        "meta_tag_title": "smartphone",
        "description": "test222",
        "model": "N-Gage QD",
    },
    {
        "product_name": "HTC",
        "meta_tag_title": "communicator",
        "description": "test333",
        "model": "7 Pro",
    },
]


def new_product():
    """Один товар целиком (поля не перемешиваются) с уникальным названием и моделью."""
    base = random.choice(PRODUCTS)
    suffix = uuid.uuid4().hex[:8]
    return {
        **base,
        "product_name": f"{base['product_name']} {suffix}",
        "model": f"{base['model']} {suffix}",
    }


def new_customer():
    """Выдуманный покупатель с уникальным email, чтобы регистрация не упиралась в дубль."""
    suffix = uuid.uuid4().hex[:10]
    return {
        "first_name": "Test",
        "last_name": "Customer",
        "email": f"autotest_{suffix}@example.com",
        "telephone": "0000000000",
        "password": "Test12345",
        "confirm_pass": "Test12345",
    }
