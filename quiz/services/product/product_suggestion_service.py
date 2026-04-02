from quiz.models import FinancialProduct


class ProductSuggestionService:
    @staticmethod
    def _dimension_to_categories():
        # mapping from quiz dimensions to product categories
        return {
            "budgeting": ["saving"],
            "savings": ["saving"],
            "debt": ["debt"],
            "protection": ["insurance"],
            "investments": ["investment"],
            "goals": ["investment", "saving"],
            "risk": ["investment"],
            "literacy": ["investment", "saving"],
            "stress": ["saving"],
        }
    @staticmethod
    def generate(findings):
        if not findings:
            return []

        # Extract dimensions from findings
        finding_dims = {f["dimension"] for f in findings}

        # Resolve categories using internal mapping
        mapping = ProductSuggestionService._dimension_to_categories()

        categories = set()
        for dim in finding_dims:
            categories.update(mapping.get(dim, []))

        # Fetch products
        products = FinancialProduct.objects.filter(
            is_active=True,
            category__in=categories
        )

        #Group products by category
        response = {}

        for product in products:
            response.setdefault(product.category, []).append({
                "name": product.name,
                "dimension": product.dimension,
                "description": product.description,
                "disclaimer": product.disclaimer
            })

        return [
            {
                "category": category,
                "products": items
            }
            for category, items in response.items()
        ]