# quiz/services/product_service.py

from quiz.models import FinancialProduct
from quiz.serializers import FinancialProductSerializer
from common.utils.hashids import decode_id


class ProductService:

    @staticmethod
    def list_products():
        products = FinancialProduct.objects.filter(is_active=True)
        return FinancialProductSerializer(products, many=True).data

    @staticmethod
    def create_product(data):
        serializer = FinancialProductSerializer(data=data)
        if serializer.is_valid():
            product = serializer.save()
            return FinancialProductSerializer(product).data, None
        return None, serializer.errors

    @staticmethod
    def update_product(product_hash, data):
        product_id = decode_id(product_hash)
        if not product_id:
            return None, {"product_id": "Invalid product id"}

        try:
            product = FinancialProduct.objects.get(pk=product_id)
        except FinancialProduct.DoesNotExist:
            return None, {"product": "Not found"}

        serializer = FinancialProductSerializer(
            product, data=data, partial=True
        )
        if serializer.is_valid():
            serializer.save()
            return serializer.data, None

        return None, serializer.errors

    @staticmethod
    def delete_product(product_hash):
        product_id = decode_id(product_hash)
        if not product_id:
            return False

        deleted, _ = FinancialProduct.objects.filter(pk=product_id).delete()
        return deleted > 0
