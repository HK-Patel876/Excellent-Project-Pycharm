import requests
import logging
from typing import Optional

class TelegramAlert:
    def __init__(self, bot_token: Optional[str] = None, chat_id: Optional[str] = None):
        self.bot_token = bot_token or "YOUR_TELEGRAM_BOT_TOKEN"
        self.chat_id = chat_id or "YOUR_CHAT_ID"
        self.base_url = f"https://api.telegram.org/bot{self.bot_token}"
        self.logger = logging.getLogger(__name__)

    async def send_alert(self, message: str) -> bool:
        """Send alert via Telegram"""
        try:
            url = f"{self.base_url}/sendMessage"
            payload = {
                "chat_id": self.chat_id,
                "text": message,
                "parse_mode": "HTML"
            }

            response = requests.post(url, json=payload, timeout=10)
            if response.status_code == 200:
                self.logger.info("Telegram alert sent successfully")
                return True
            else:
                self.logger.error(f"Failed to send Telegram alert: {response.text}")
                return False

        except Exception as e:
            self.logger.error(f"Error sending Telegram alert: {e}")
            return False

    async def send_system_startup_alert(self):
        """Send system startup alert"""
        message = (
            "🚀 AI Trading System Started\n"
            "All systems are operational and monitoring is active."
        )
        return await self.send_alert(message)

    async def send_system_shutdown_alert(self):
        """Send system shutdown alert"""
        message = "🛑 AI Trading System Shutting Down"
        return await self.send_alert(message)

    async def send_trade_alert(self, symbol: str, action: str, quantity: float, price: float, reason: str):
        """Send trade execution alert"""
        message = (
            "💰 Trade Executed\n"
            f"Symbol: {symbol}\n"
            f"Action: {action}\n"
            f"Quantity: {quantity}\n"
            f"Price: ${price:.2f}\n"
            f"Reason: {reason}"
        )
        return await self.send_alert(message)

    async def send_error_alert(self, error_message: str, component: str = "Unknown"):
        """Send error alert"""
        message = (
            "❌ System Error\n"
            f"Component: {component}\n"
            f"Error: {error_message}"
        )
        return await self.send_alert(message)