from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties
from aiocryptopay import AioCryptoPay, Networks

from bot.config import BOT_TOKEN, CRYPTOPAY_TOKEN, CRYPTOPAY_NETWORK

bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()

network = Networks.MAIN_NET if CRYPTOPAY_NETWORK.lower() == "mainnet" else Networks.TEST_NET
crypto = AioCryptoPay(token=CRYPTOPAY_TOKEN, network=network)