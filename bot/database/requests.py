from sqlalchemy import select, delete, update
from bot.database.engine import async_session_maker
from bot.database.models import User, Category, Product, CartItem, Order

async def get_or_create_user(telegram_id: int, username: str, full_name: str):
    async with async_session_maker() as session:
        result = await session.execute(select(User).where(User.telegram_id == telegram_id))
        user = result.scalar_one_or_none()
        if not user:
            user = User(telegram_id=telegram_id, username=username, full_name=full_name)
            session.add(user)
            await session.commit()
        return user

async def get_categories():
    async with async_session_maker() as session:
        result = await session.execute(select(Category))
        return result.scalars().all()

async def create_category(name: str):
    async with async_session_maker() as session:
        category = Category(name=name)
        session.add(category)
        await session.commit()
        return category

async def get_products_by_category(category_id: int):
    async with async_session_maker() as session:
        result = await session.execute(select(Product).where(Product.category_id == category_id))
        return result.scalars().all()

async def get_product(product_id: int):
    async with async_session_maker() as session:
        result = await session.execute(select(Product).where(Product.id == product_id))
        return result.scalar_one_or_none()

async def create_product(category_id: int, name: str, description: str, price: float, image_id: str):
    async with async_session_maker() as session:
        product = Product(category_id=category_id, name=name, description=description, price=price, image_id=image_id)
        session.add(product)
        await session.commit()
        return product

async def add_to_cart(user_id: int, product_id: int):
    async with async_session_maker() as session:
        result = await session.execute(select(CartItem).where(CartItem.user_id == user_id, CartItem.product_id == product_id))
        cart_item = result.scalar_one_or_none()
        if cart_item:
            cart_item.quantity += 1
        else:
            cart_item = CartItem(user_id=user_id, product_id=product_id)
            session.add(cart_item)
        await session.commit()

async def get_cart(user_id: int):
    async with async_session_maker() as session:
        result = await session.execute(select(CartItem).where(CartItem.user_id == user_id))
        cart_items = result.scalars().all()

        # Load products for cart items
        for item in cart_items:
             product_result = await session.execute(select(Product).where(Product.id == item.product_id))
             item.product = product_result.scalar_one_or_none()
        return cart_items

async def clear_cart(user_id: int):
    async with async_session_maker() as session:
        await session.execute(delete(CartItem).where(CartItem.user_id == user_id))
        await session.commit()

async def remove_from_cart(user_id: int, product_id: int):
    async with async_session_maker() as session:
        await session.execute(delete(CartItem).where(CartItem.user_id == user_id, CartItem.product_id == product_id))
        await session.commit()

async def create_order(user_id: int, invoice_id: int, amount: float):
    async with async_session_maker() as session:
        order = Order(user_id=user_id, invoice_id=invoice_id, amount=amount)
        session.add(order)
        await session.commit()
        return order

async def get_order_by_invoice(invoice_id: int):
    async with async_session_maker() as session:
        result = await session.execute(select(Order).where(Order.invoice_id == invoice_id))
        return result.scalar_one_or_none()

async def update_order_status(invoice_id: int, status: str):
    async with async_session_maker() as session:
        await session.execute(update(Order).where(Order.invoice_id == invoice_id).values(status=status))
        await session.commit()

async def get_all_users():
    async with async_session_maker() as session:
        result = await session.execute(select(User))
        return result.scalars().all()

async def get_user_orders(user_id: int):
    async with async_session_maker() as session:
        result = await session.execute(select(Order).where(Order.user_id == user_id).order_by(Order.id.desc()).limit(10))
        return result.scalars().all()