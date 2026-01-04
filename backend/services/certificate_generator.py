from PIL import Image, ImageDraw, ImageFont
from io import BytesIO
import os
from datetime import datetime
from typing import Optional
import uuid
import base64

class CertificateGenerator:
    """
    Generate Green Trust Certificates with dynamic data overlay
    """
    
    def __init__(self):
        self.output_dir = os.path.join(os.path.dirname(__file__), "..", "..", "certificates")
        os.makedirs(self.output_dir, exist_ok=True)
        
        # Certificate dimensions (A4 landscape ratio)
        self.width = 1200
        self.height = 850
        
        # Colors - Premium green theme
        self.colors = {
            "bg_gradient_start": "#0a1f0a",  # Dark green
            "bg_gradient_end": "#1a4d1a",
            "primary": "#2ecc71",  # Bright green
            "secondary": "#27ae60",
            "gold": "#f39c12",
            "white": "#ffffff",
            "light_gray": "#ecf0f1",
            "dark_text": "#2c3e50"
        }
    
    def generate_certificate(
        self,
        certificate_id: str,
        seller_name: str,
        buyer_name: str,
        material_name: str,
        weight_kg: float,
        carbon_saved_kg: float,
        water_saved_liters: float,
        trees_equivalent: float,
        energy_saved_kwh: float,
        scrap_image: Optional[bytes] = None,
        latitude: Optional[float] = None,
        longitude: Optional[float] = None
    ) -> tuple[bytes, str]:
        """
        Generate a Green Trust Certificate
        
        Returns:
            tuple: (certificate bytes, file path)
        """
        # Create base certificate
        img = Image.new('RGB', (self.width, self.height), color='#0d2818')
        draw = ImageDraw.Draw(img)
        
        # Draw gradient background
        self._draw_gradient_background(draw)
        
        # Draw decorative elements
        self._draw_decorative_elements(draw)
        
        # Draw header
        self._draw_header(draw, certificate_id)
        
        # Draw main content
        self._draw_content(
            draw, img,
            seller_name, buyer_name,
            material_name, weight_kg,
            carbon_saved_kg, water_saved_liters,
            trees_equivalent, energy_saved_kwh
        )
        
        # Draw scrap image with geo-stamp if provided
        if scrap_image:
            self._overlay_scrap_image(img, scrap_image, latitude, longitude)
        
        # Draw footer
        self._draw_footer(draw)
        
        # Save certificate
        filename = f"certificate_{certificate_id}.png"
        filepath = os.path.join(self.output_dir, filename)
        img.save(filepath, 'PNG', quality=95)
        
        # Also return as bytes
        buffer = BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        
        return buffer.getvalue(), filepath
    
    def _draw_gradient_background(self, draw: ImageDraw.Draw):
        """Draw gradient background"""
        for y in range(self.height):
            ratio = y / self.height
            r = int(10 + ratio * 16)
            g = int(31 + ratio * 46)
            b = int(10 + ratio * 16)
            draw.line([(0, y), (self.width, y)], fill=(r, g, b))
    
    def _draw_decorative_elements(self, draw: ImageDraw.Draw):
        """Draw decorative border and patterns"""
        # Outer border
        draw.rectangle([20, 20, self.width-20, self.height-20], outline="#2ecc71", width=3)
        draw.rectangle([30, 30, self.width-30, self.height-30], outline="#27ae60", width=1)
        
        # Corner decorations
        corner_size = 40
        for x, y in [(35, 35), (self.width-75, 35), (35, self.height-75), (self.width-75, self.height-75)]:
            draw.ellipse([x, y, x+corner_size, y+corner_size], outline="#f39c12", width=2)
    
    def _draw_header(self, draw: ImageDraw.Draw, certificate_id: str):
        """Draw certificate header"""
        # Try to use a nice font, fallback to default
        try:
            title_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 48)
            subtitle_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 24)
            id_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 14)
        except:
            title_font = ImageFont.load_default()
            subtitle_font = ImageFont.load_default()
            id_font = ImageFont.load_default()
        
        # Main title
        title = "🌿 GREEN TRUST CERTIFICATE 🌿"
        draw.text((self.width//2, 70), title, fill="#2ecc71", font=title_font, anchor="mm")
        
        # Subtitle
        subtitle = "Verified Contribution to India's Circular Economy"
        draw.text((self.width//2, 120), subtitle, fill="#ecf0f1", font=subtitle_font, anchor="mm")
        
        # Certificate ID
        draw.text((self.width//2, 150), f"Certificate ID: {certificate_id}", fill="#888888", font=id_font, anchor="mm")
    
    def _draw_content(
        self, draw: ImageDraw.Draw, img: Image.Image,
        seller_name: str, buyer_name: str,
        material_name: str, weight_kg: float,
        carbon_kg: float, water_liters: float,
        trees: float, energy_kwh: float
    ):
        """Draw main certificate content"""
        try:
            label_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
            value_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
            impact_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 28)
            small_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 14)
        except:
            label_font = ImageFont.load_default()
            value_font = ImageFont.load_default()
            impact_font = ImageFont.load_default()
            small_font = ImageFont.load_default()
        
        # Transaction details section
        y_start = 200
        
        # Seller info
        draw.text((100, y_start), "GREEN WARRIOR (SELLER)", fill="#888888", font=small_font)
        draw.text((100, y_start + 20), seller_name, fill="#ffffff", font=value_font)
        
        # Arrow
        draw.text((self.width//2, y_start + 20), "→", fill="#2ecc71", font=impact_font, anchor="mm")
        
        # Buyer info
        draw.text((self.width - 300, y_start), "ECO PARTNER (BUYER)", fill="#888888", font=small_font)
        draw.text((self.width - 300, y_start + 20), buyer_name, fill="#ffffff", font=value_font)
        
        # Material & Weight
        y_start = 280
        draw.rectangle([80, y_start, self.width - 80, y_start + 70], fill="#1a3d1a", outline="#2ecc71")
        draw.text((100, y_start + 15), "MATERIAL", fill="#888888", font=small_font)
        draw.text((100, y_start + 35), material_name, fill="#2ecc71", font=value_font)
        draw.text((400, y_start + 15), "WEIGHT", fill="#888888", font=small_font)
        draw.text((400, y_start + 35), f"{weight_kg} kg", fill="#f39c12", font=value_font)
        
        # Impact section
        y_start = 380
        draw.text((self.width//2, y_start), "🌍 ENVIRONMENTAL IMPACT 🌍", fill="#f39c12", font=value_font, anchor="mm")
        
        # Impact boxes
        impacts = [
            ("🌿 CO₂ SAVED", f"{carbon_kg} kg", "Less pollution"),
            ("💧 WATER SAVED", f"{water_liters} L", "Clean water preserved"),
            ("🌳 TREES", f"{trees:.2f}", "Forests protected"),
            ("⚡ ENERGY", f"{energy_kwh} kWh", "Power conserved")
        ]
        
        box_width = 240
        box_start = 80
        y_pos = y_start + 40
        
        for i, (label, value, desc) in enumerate(impacts):
            x = box_start + i * (box_width + 20)
            draw.rectangle([x, y_pos, x + box_width, y_pos + 100], fill="#0d2d0d", outline="#2ecc71")
            draw.text((x + box_width//2, y_pos + 20), label, fill="#888888", font=small_font, anchor="mm")
            draw.text((x + box_width//2, y_pos + 50), value, fill="#2ecc71", font=impact_font, anchor="mm")
            draw.text((x + box_width//2, y_pos + 85), desc, fill="#666666", font=small_font, anchor="mm")
    
    def _overlay_scrap_image(self, img: Image.Image, scrap_image: bytes, lat: float = None, lon: float = None):
        """Overlay the scrap image with geotag stamp"""
        try:
            scrap = Image.open(BytesIO(scrap_image))
            scrap.thumbnail((200, 150))
            
            # Position in bottom left
            x, y = 80, self.height - 200
            
            # Add border
            border = Image.new('RGB', (scrap.width + 10, scrap.height + 10), '#2ecc71')
            border.paste(scrap, (5, 5))
            img.paste(border, (x, y))
            
            # Add geo-stamp if coordinates available
            if lat and lon:
                draw = ImageDraw.Draw(img)
                try:
                    geo_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 10)
                except:
                    geo_font = ImageFont.load_default()
                geo_text = f"📍 {lat:.4f}, {lon:.4f}"
                draw.text((x, y + scrap.height + 15), geo_text, fill="#888888", font=geo_font)
        except Exception as e:
            print(f"Failed to overlay scrap image: {e}")
    
    def _draw_footer(self, draw: ImageDraw.Draw):
        """Draw certificate footer"""
        try:
            footer_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
        except:
            footer_font = ImageFont.load_default()
        
        date_str = datetime.now().strftime("%d %B %Y")
        draw.text((self.width//2, self.height - 60), f"Issued on {date_str}", fill="#888888", font=footer_font, anchor="mm")
        draw.text((self.width//2, self.height - 40), "GENESIS BHARAT - Powering India's Circular Economy", fill="#2ecc71", font=footer_font, anchor="mm")
    
    def generate_certificate_id(self) -> str:
        """Generate a unique certificate ID"""
        return f"GB-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:8].upper()}"

# Singleton instance
certificate_generator = CertificateGenerator()
