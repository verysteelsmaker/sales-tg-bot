from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery
from bot.database.requests import (
    get_or_create_user, get_categories, get_products_by_category,
    get_product, add_to_cart, get_cart, clear_cart, remove_from_cart,
    create_order, get_order_by_invoice, update_order_status, get_user_orders
)
from bot.keyboards.inline import (
    main_menu, categories_keyboard, products_keyboard,
    product_details_keyboard, cart_keyboard, payment_keyboard
)
from bot.bot_instance import crypto

user_router = Router()

@user_router.message(CommandStart())
async def start_cmd(message: Message):
    user = message.from_user
    await get_or_create_user(user.id, user.username, user.full_name)
    await message.answer(
        f"👋 Welcome to the store, {user.first_name}!\nChoose an option below:",
        reply_markup=main_menu()
    )

@user_router.callback_query(F.data == "main_menu")
async def cb_main_menu(callback: CallbackQuery):
    if callback.message.photo:
        await callback.message.delete()
        await callback.message.answer("Choose an option below:", reply_markup=main_menu())
    else:
        await callback.message.edit_text(
            "Choose an option below:",
            reply_markup=main_menu()
        )

@user_router.callback_query(F.data == "catalog")
async def cb_catalog(callback: CallbackQuery):
    categories = await get_categories()
    if not categories:
        if callback.message.photo:
            await callback.message.delete()
            return await callback.message.answer("The catalog is currently empty.", reply_markup=main_menu())
        return await callback.message.edit_text("The catalog is currently empty.", reply_markup=main_menu())

    if callback.message.photo:
         await callback.message.delete()
         await callback.message.answer("📂 Choose a category:", reply_markup=categories_keyboard(categories))
    else:
         await callback.message.edit_text("📂 Choose a category:", reply_markup=categories_keyboard(categories))

@user_router.callback_query(F.data.startswith("category_"))
async def cb_category(callback: CallbackQuery):
    category_id = int(callback.data.split("_")[1])
    products = await get_products_by_category(category_id)
    if not products:
        return await callback.answer("This category is empty.", show_alert=True)

    if callback.message.photo:
        await callback.message.delete()
        await callback.message.answer("🛍 Choose a product:", reply_markup=products_keyboard(products, category_id))
    else:
        await callback.message.edit_text("🛍 Choose a product:", reply_markup=products_keyboard(products, category_id))

@user_router.callback_query(F.data.startswith("product_"))
async def cb_product(callback: CallbackQuery):
    product_id = int(callback.data.split("_")[1])
    product = await get_product(product_id)
    if not product:
        return await callback.answer("Product not found.", show_alert=True)

    text = f"<b>{product.name}</b>\n\n{product.description}\n\nPrice: ${product.price:.2f}"

    if product.image_id:
        if callback.message.photo:
             await callback.message.delete()
        elif callback.message.text:
             await callback.message.delete()
        await callback.message.answer_photo(
            photo=product.image_id,
            caption=text,
            reply_markup=product_details_keyboard(product.id, product.category_id)
        )
    else:
        if callback.message.photo:
             await callback.message.delete()
             await callback.message.answer(text, reply_markup=product_details_keyboard(product.id, product.category_id))
        else:
             await callback.message.edit_text(text, reply_markup=product_details_keyboard(product.id, product.category_id))

@user_router.callback_query(F.data.startswith("add_cart_"))
async def cb_add_cart(callback: CallbackQuery):
    product_id = int(callback.data.split("_")[2])
    await add_to_cart(callback.from_user.id, product_id)
    await callback.answer("✅ Added to cart!", show_alert=False)

@user_router.callback_query(F.data == "cart")
async def cb_cart(callback: CallbackQuery):
    cart_items = await get_cart(callback.from_user.id)
    if not cart_items:
        if callback.message.photo:
            await callback.message.delete()
            return await callback.message.answer("🛒 Your cart is empty.", reply_markup=main_menu())
        return await callback.message.edit_text("🛒 Your cart is empty.", reply_markup=main_menu())

    total_price = sum([item.product.price * item.quantity for item in cart_items])
    text = "🛒 <b>Your Cart:</b>\n\n"
    for item in cart_items:
        text += f"▪️ {item.product.name} - {item.quantity}x (${item.product.price:.2f} each)\n"
    text += f"\n<b>Total:</b> ${total_price:.2f}"

    if callback.message.photo:
        await callback.message.delete()
        await callback.message.answer(text, reply_markup=cart_keyboard(cart_items, total_price))
    else:
        await callback.message.edit_text(text, reply_markup=cart_keyboard(cart_items, total_price))

@user_router.callback_query(F.data.startswith("remove_cart_"))
async def cb_remove_cart(callback: CallbackQuery):
    product_id = int(callback.data.split("_")[2])
    await remove_from_cart(callback.from_user.id, product_id)
    await cb_cart(callback) # refresh cart

@user_router.callback_query(F.data == "clear_cart")
async def cb_clear_cart(callback: CallbackQuery):
    await clear_cart(callback.from_user.id)
    await callback.answer("Cart cleared.")
    await cb_cart(callback)

@user_router.callback_query(F.data == "checkout")
async def cb_checkout(callback: CallbackQuery):
    cart_items = await get_cart(callback.from_user.id)
    if not cart_items:
         return await callback.answer("Cart is empty.", show_alert=True)

    total_price = sum([item.product.price * item.quantity for item in cart_items])

    # Create CryptoPay invoice
    # You might want to exchange USD to USDT or other currency, here we assume USDT
    invoice = await crypto.create_invoice(asset='USDT', amount=total_price)

    await create_order(callback.from_user.id, invoice.invoice_id, total_price)
    await clear_cart(callback.from_user.id)

    if callback.message.photo:
        await callback.message.delete()
        await callback.message.answer(
            f"🧾 <b>Order created!</b>\n\nTotal to pay: {total_price} USDT\n\nPlease pay using the button below.",
            reply_markup=payment_keyboard(invoice.pay_url, invoice.invoice_id)
        )
    else:
        await callback.message.edit_text(
            f"🧾 <b>Order created!</b>\n\nTotal to pay: {total_price} USDT\n\nPlease pay using the button below.",
            reply_markup=payment_keyboard(invoice.pay_url, invoice.invoice_id)
        )

@user_router.callback_query(F.data.startswith("check_payment_"))
async def cb_check_payment(callback: CallbackQuery):
    invoice_id = int(callback.data.split("_")[2])
    invoices = await crypto.get_invoices(invoice_ids=invoice_id)
    if not invoices:
        return await callback.answer("Invoice not found.", show_alert=True)

    invoice = invoices[0]
    if invoice.status == 'paid':
        await update_order_status(invoice_id, "paid")
        await callback.message.edit_text("✅ Payment successful! Your order will be processed.", reply_markup=main_menu())
    else:
        await callback.answer(f"Status: {invoice.status}. Please wait or pay if you haven't.", show_alert=True)

@user_router.callback_query(F.data == "orders")
async def cb_orders(callback: CallbackQuery):
    orders = await get_user_orders(callback.from_user.id)

    if not orders:
        if callback.message.photo:
             await callback.message.delete()
             return await callback.message.answer("📦 You don't have any orders yet.", reply_markup=main_menu())
        return await callback.message.edit_text("📦 You don't have any orders yet.", reply_markup=main_menu())

    text = "📦 <b>Your Last Orders:</b>\n\n"
    for order in orders:
        status_emoji = "⏳" if order.status == "pending" else "✅" if order.status == "paid" else "❌"
        text += f"🧾 Invoice #{order.invoice_id}\n💰 Amount: {order.amount} USDT\n📊 Status: {status_emoji} {order.status}\n\n"

    if callback.message.photo:
        await callback.message.delete()
        await callback.message.answer(text, reply_markup=main_menu())
    else:
        await callback.message.edit_text(text, reply_markup=main_menu())