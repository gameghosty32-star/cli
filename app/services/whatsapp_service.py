import re
import urllib.parse
from typing import Optional


class WhatsAppService:
    def __init__(self):
        # Angola country code is +244
        self.angola_pattern = re.compile(r'^(\+244|244)?[9][0-9]{8}$')

    def validate_whatsapp_number(self, number: str) -> bool:
        """Validate WhatsApp number format for Angola"""
        # Remove spaces, dashes, etc.
        clean_number = re.sub(r'[^\d]', '', number)

        # Check if it matches Angola mobile pattern
        return bool(self.angola_pattern.match(clean_number))

    def format_number(self, number: str) -> Optional[str]:
        """Format number to international format"""
        if not self.validate_whatsapp_number(number):
            return None

        clean_number = re.sub(r'[^\d]', '', number)

        # Add country code if missing
        if clean_number.startswith('9'):
            clean_number = '244' + clean_number

        return clean_number

    def format_payload(self, order, wa_number: str) -> Optional[str]:
        """Format WhatsApp URL with order payload"""
        formatted_number = self.format_number(wa_number)
        if not formatted_number:
            return None

        # Create message payload
        message = self._create_order_message(order)

        # URL encode the message
        encoded_message = urllib.parse.quote(message)

        return f"https://wa.me/{formatted_number}?text={encoded_message}"

    def _create_order_message(self, order) -> str:
        """Create WhatsApp message for order"""
        lines = [
            "🛒 *Novo Pedido*",
            f"Pedido #{order.id}",
            f"Cliente: {order.buyer.email}",
            "",
            "*Itens:*"
        ]

        # Add order items (assuming order has items relationship)
        if hasattr(order, 'items'):
            for item in order.items:
                lines.append(f"• {item.product.name} x{item.quantity} - {item.product.price * item.quantity} Kz")

        lines.extend([
            "",
            f"*Total: {order.total_kwanza} Kz*",
            "",
            "📱 Por favor, confirme o pedido e forneça informações de pagamento.",
            "",
            "_Mensagem automática do sistema_"
        ])

        return "\n".join(lines)
