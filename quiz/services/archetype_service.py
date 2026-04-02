from typing import Dict, Optional, Tuple
from django.db.models import Prefetch
import math
import logging

from quiz.models import FinancialArchetype, ArchetypeDimensionExpectation, UserQuizAttempt
from quiz.serializers import ArchetypeDimensionExpectationSerializer, ArchetypeSerializer



logger = logging.getLogger(__name__)

class ArchetypeService:
    """
    Service class to handle the assignment of financial archetypes to users
    based on their quiz results using a weighted Euclidean distance algorithm.
    """

    @staticmethod
    def assign_archetype(attempt: UserQuizAttempt) -> Tuple[Optional[str], Optional[str]]:
        """
        Assigns the best matching financial archetype to a quiz attempt.
        
        Logic: d = sqrt( sum( (weight * (user_score - expected_score))^2 ) )
        """
        # 1. Get dimension scores as dict {dimension: score}
        dimension_scores: Dict[str, float] = {
            comp.dimension: comp.score
            for comp in attempt.score_components.all()
        }

        if not dimension_scores:
            logger.warning(f"No dimension scores found for attempt {attempt.id}")
            return None, None

        # 2. Get all active archetypes with their expectations preloaded
        archetypes = FinancialArchetype.objects.filter(is_active=True).prefetch_related(
            Prefetch(
                "dimension_expectations",
                queryset=ArchetypeDimensionExpectation.objects.all(),
                to_attr="expectations_list"
            )
        )

        if not archetypes.exists():
            logger.error("No active archetypes found in database")
            return None, None

        min_distance = float('inf')
        best_archetype = None
        best_description = None

        # 3. Calculate distance for each archetype
        for archetype in archetypes:
            expectations = {exp.dimension: exp for exp in archetype.expectations_list}

            if not expectations:
                continue  # skip archetypes with no expectations defined

            distance_squared = 0.0
            total_weight = 0.0

            for dim, exp in expectations.items():
                user_score = dimension_scores.get(dim)
                if user_score is None:
                    # If user has no score for this dimension, treat as neutral (5.0 on 0-10 scale)
                    user_score = 5.0
                    logger.debug(f"Missing dimension '{dim}' for attempt {attempt.id} - using neutral 5.0")

                # Apply weight and calculate squared difference
                diff = user_score - exp.expected_score
                weighted_diff = (diff ** 2) * exp.weight
                
                distance_squared += weighted_diff
                total_weight += exp.weight

            # Calculate Weighted RMSE (Root Mean Square Error)
            # This normalizes the distance so it's not affected by number of dimensions
            if total_weight > 0:
                distance = math.sqrt(distance_squared / total_weight)
            else:
                distance = float('inf')

            # 4. Identify the closest match
            if distance < min_distance:
                min_distance = distance
                best_archetype = archetype.name
                best_description = archetype.description

        if best_archetype:
            # Save the assigned archetype and summary to the attempt object
            attempt.archetype = best_archetype
            attempt.summary = best_description
            attempt.save(update_fields=['archetype', 'summary'])
        
            logger.info(f"Assigned archetype '{best_archetype}' to attempt {attempt.id}")
            return best_archetype, best_description
        
        logger.warning(f"Could not assign archetype to attempt {attempt.id}")
        return None, None
    

    @staticmethod
    def list_archetypes(archetype_id: Optional[int] = None):
        """
        Fetches all archetypes or a specific one if archetype_id is provided.
        """
        from quiz.serializers import ArchetypeSerializer
        
        if archetype_id:
            archetypes = FinancialArchetype.objects.filter(id=archetype_id)
        else:
            archetypes = FinancialArchetype.objects.all()
            
        # Using the serializer ensures the id is encoded via the get_archetype_id method
        serializer = ArchetypeSerializer(archetypes, many=True)
        return serializer.data

    @staticmethod
    def create_archetype(data):
        
        required_fields = ["name", "archetype_image", "description"]
        errors = {}

        # Check all required fields are present
        for field in required_fields:
            if field not in data or not data[field]:
                errors[field] = "This field is required"

        if errors:
            return None, errors

        try:
            # Create the archetype with the new image field
            archetype = FinancialArchetype.objects.create(
                name=data["name"],
                description=data["description"],
                archetype_image=data["archetype_image"],           # ← new field added
            )

            serializer = ArchetypeSerializer(archetype)
            return serializer.data, None

        except Exception as e:
            # Handle case when name already exists (unique constraint violation)
            if 'unique constraint' in str(e).lower() and 'name' in str(e).lower():
                return None, {
                    "name": "An archetype with this name already exists."
                }
            # Fallback for other integrity errors
            return None, {
                "error": "Database error occurred while creating archetype.",
                "detail": str(e)
            }

        except Exception as e:
            # Catch any other unexpected errors
            return None, {
                "error": "Failed to create archetype.",
                "detail": str(e)
            }

    @staticmethod
    def update_archetype(archetype_id: int, data: dict):
        try:
            archetype = FinancialArchetype.objects.get(pk=archetype_id)
        except FinancialArchetype.DoesNotExist:
            return None, {"archetype": "Not found"}

        for field in ["name", "archetype_image", "description"]:
            if field in data:
                setattr(archetype, field, data[field])

        archetype.save()
        serializer = ArchetypeSerializer(archetype)
        return serializer.data, None

    @staticmethod
    def delete_archetype(archetype_id: int) -> bool:
        deleted, _ = FinancialArchetype.objects.filter(pk=archetype_id).delete()
        return deleted > 0
    




    #expectation methods
    @staticmethod
    def list_expectations(archetype_id: Optional[int] = None):
        """
        Fetches all expectations or filters by archetype if ID is provided.
        """
        
        if archetype_id:
            expectations = ArchetypeDimensionExpectation.objects.filter(archetype_id=archetype_id)
        else:
            expectations = ArchetypeDimensionExpectation.objects.all()
            
        return ArchetypeDimensionExpectationSerializer(expectations, many=True).data

    @staticmethod
    def save_expectations(archetype_id, payload):
        """
        Refactoring to support bulk saving of expectations.
        Following the 'like answer services' pattern: remove previous and save new.
        """
        # 1. Remove previous expectations for this archetype
        ArchetypeDimensionExpectation.objects.filter(archetype_id=archetype_id).delete()

        expectations_data = payload.get("expectations", [])
        created_data = []
        errors = {}

        # 2. Iterate and save new expectations
        for index, item in enumerate(expectations_data):
            # Add archetype_id if not present in item
            item['archetype_id'] = archetype_id
            
            serializer = ArchetypeDimensionExpectationSerializer(data=item)
            if serializer.is_valid():
                instance = serializer.save(archetype_id=archetype_id)
                created_data.append(ArchetypeDimensionExpectationSerializer(instance).data)
            else:
                errors[f"expectation_{index}"] = serializer.errors

        if errors:
            return None, errors

        return created_data, None

    @staticmethod
    def update_expectation(expectation_id: int, data: dict):
        from quiz.serializers import ArchetypeDimensionExpectationSerializer
        try:
            instance = ArchetypeDimensionExpectation.objects.get(pk=expectation_id)
        except ArchetypeDimensionExpectation.DoesNotExist:
            return None, {"error": "Not found"}

        serializer = ArchetypeDimensionExpectationSerializer(instance, data=data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return serializer.data, None
        return None, serializer.errors

    @staticmethod
    def delete_expectation(expectation_id: int) -> bool:
        deleted, _ = ArchetypeDimensionExpectation.objects.filter(pk=expectation_id).delete()
        return deleted > 0