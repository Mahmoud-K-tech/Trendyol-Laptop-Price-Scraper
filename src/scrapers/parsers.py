
import json
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from src.exceptions import ValidationException
from src.models.base import Laptop
from src.utils.validators import validate_price

class BaseParser(ABC):
    @abstractmethod
    def parse_list_page(self, response: Any) -> List[Dict[str, Any]]:
        pass
    @abstractmethod
    def parse_product_page(self, response: Any) -> Dict[str, Any]:
        pass

class TrendyolLaptopParser(BaseParser):
    def parse_list_page(self, response: Any) -> List[Dict[str, Any]]:
       
        products = []
        seen_urls = set()
        try:
            all_links = response.css("a::attr(href)").getall()
            
            for href in all_links:
                if not href: continue
                
                full_url = response.urljoin(href)
                
                if ("-p-" in full_url or "merchantId=" in full_url) and full_url not in seen_urls:
                    seen_urls.add(full_url)
                    products.append({"url": full_url})

        except Exception as error:
            raise ValidationException(f"Failed to parse list: {str(error)}") from error

        return products

    def parse_product_page(self, response: Any) -> Dict[str, Any]:
        """
        Extracts product details using Meta Tags & JSON-LD (More Robust).
        """
        product_name = None
        price = 0.0
        brand = "Unknown"

        try:
            product_name = response.xpath('//meta[@property="og:title"]/@content').get() or \
                           response.xpath('//meta[@name="title"]/@content').get()

            price_meta = response.xpath('//meta[@property="product:price:amount"]/@content').get() or \
                         response.xpath('//meta[@name="twitter:data1"]/@content').get()
            
            if price_meta:
                price = float(price_meta)
        except:
            pass

        if not product_name or price == 0.0:
            try:
                scripts = response.xpath('//script[@type="application/ld+json"]/text()').getall()
                for script in scripts:
                    try:
                        data = json.loads(script)
                        if isinstance(data, dict) and data.get('@type') == 'Product':
                            if not product_name:
                                product_name = data.get('name')
                            if not brand or brand == "Unknown":
                                brand = data.get('brand', {}).get('name', 'Unknown')
                            
                            offers = data.get('offers')
                            if offers:
                                if isinstance(offers, list):
                                    offers = offers[0] 
                                price_val = offers.get('price')
                                if price_val:
                                    price = float(price_val)
                            break
                    except:
                        continue
            except:
                pass

        if not product_name:
            product_name = response.css("h1.pr-new-br span::text").get() or \
                           response.css("h1.product-name::text").get()
        
        if price == 0.0:
            price_text = response.css("span.prc-dsc::text").get() or \
                         response.css("span.prc-slg::text").get()
            if price_text:
                price = validate_price(price_text)

        if not product_name:
             page_title = response.css("title::text").get()
             raise ValidationException(f"Empty product page. Page title was: {page_title}")

        return {
            "product_name": product_name.strip(),
            "price": price,
            "rating": 0.0,
            "review_count": 0,
            "brand": brand,
            "url": response.url,
        }