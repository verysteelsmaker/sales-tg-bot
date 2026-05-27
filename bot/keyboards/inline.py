from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from bot.database.models import Category, Product

def main_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🛒 Catalog", callback_data="catalog")],
        [InlineKeyboardButton(text="🛍 My Cart", callback_data="cart")],
        [InlineKeyboardButton(text="📦 My Orders", callback_data="orders")]
    ])

def categories_keyboard(categories: list[Category]) -> InlineKeyboardMarkup:
    keyboard = []
    for category in categories:
        keyboard.append([InlineKeyboardButton(text=category.name, callback_data=f"category_{category.id}")])
    keyboard.append([InlineKeyboardButton(text="🔙 Back", callback_data="main_menu")])
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

def products_keyboard(products: list[Product], category_id: int) -> InlineKeyboardMarkup:
    keyboard = []
    for product in products:
        keyboard.append([InlineKeyboardButton(text=f"{product.name} - ${product.price}", callback_data=f"product_{product.id}")])
    keyboard.append([InlineKeyboardButton(text="🔙 Back to Categories", callback_data="catalog")])
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

def product_details_keyboard(product_id: int, category_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ Add to Cart", callback_data=f"add_cart_{product_id}")],
        [InlineKeyboardButton(text="🔙 Back", callback_data=f"category_{category_id}")],
        [InlineKeyboardButton(text="🛍 Go to Cart", callback_data="cart")]
    ])

def cart_keyboard(cart_items: list, total_price: float) -> InlineKeyboardMarkup:
    keyboard = []
    for item in cart_items:
        keyboard.append([
            InlineKeyboardButton(text=f"❌ Remove {item.product.name}", callback_data=f"remove_cart_{item.product_id}")
        ])

    if cart_items:
        keyboard.append([InlineKeyboardButton(text=f"💳 Checkout (${total_price:.2f})", callback_data="checkout")])
        keyboard.append([InlineKeyboardButton(text="🗑 Clear Cart", callback_data="clear_cart")])

    keyboard.append([InlineKeyboardButton(text="🔙 Main Menu", callback_data="main_menu")])
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

def payment_keyboard(pay_url: str, invoice_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💸 Pay via CryptoBot", url=pay_url)],
        [InlineKeyboardButton(text="🔄 Check Payment", callback_data=f"check_payment_{invoice_id}")],
        [InlineKeyboardButton(text="🔙 Cancel", callback_data="main_menu")]
    ])

def admin_main_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ Add Category", callback_data="admin_add_category")],
        [InlineKeyboardButton(text="➕ Add Product", callback_data="admin_add_product")],
        [InlineKeyboardButton(text="📢 Broadcast", callback_data="admin_broadcast")],
        [InlineKeyboardButton(text="🔙 User Menu", callback_data="main_menu")]
    ])

def admin_categories_keyboard(categories: list[Category]) -> InlineKeyboardMarkup:
    keyboard = []
    for category in categories:
        keyboard.append([InlineKeyboardButton(text=category.name, callback_data=f"admin_select_cat_{category.id}")])
    keyboard.append([InlineKeyboardButton(text="🔙 Cancel", callback_data="admin_menu")])
    return InlineKeyboardMarkup(inline_keyboard=keyboard)