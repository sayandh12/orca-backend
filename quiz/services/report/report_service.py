import io
import base64   
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')
from quiz.models import (
    UserQuizAttempt,
    FinancialScoreComponent,
    FinancialArchetype,
    UserAnswer,
    QuizQuestion
)
from django.db.models import Count
from quiz.services.insight_service import InsightService
from quiz.services.product.product_suggestion_service import ProductSuggestionService
from common.utils.hashids import encode_id, decode_id
from quiz.services.report.detailed_finding_service import DetailedFindingService
from quiz.services.report.action_plan_service import ActionPlanService


class ReportService:
    """
    Generates a full Personalized Financial Wellness Report
    """

    @staticmethod
    def generate_report(user, attempt_id):

        try:
            attempt = UserQuizAttempt.objects.select_related("quiz", "user").get(
                pk=attempt_id,
                user=user,
            )

        except UserQuizAttempt.DoesNotExist:
            return None, {"attempt": "Attempt not found"}


        # USER PROFILE DETAILS
        # ============================
        user=attempt.user
        profile = getattr(attempt.user, "profile", None)

        full_name = " ".join(
                part for part in [user.first_name, user.last_name] if part
        ) or None

        user_profile_data = {
            "name":full_name,
            "email": attempt.user.email,
            "age": profile.age if profile else None,
            "gender": profile.gender if profile else None,
            "location": profile.location if profile else None,
            "annual_income": (
                float(profile.annual_income) if profile and profile.annual_income else None
            ),
            "employment_type": profile.employment_type if profile else None,
        }

        archetype_image = None
        if attempt.archetype:
            try:
                archetype_obj = FinancialArchetype.objects.get(name=attempt.archetype)
                if archetype_obj.archetype_image:
                    archetype_image = archetype_obj.archetype_image.url
            except FinancialArchetype.DoesNotExist:
                pass

        profile_summary = {
            "user_profile": user_profile_data,
            "quiz_title": attempt.quiz.title,
            "archetype": attempt.archetype or "Not Assigned",
            "archetype_image": archetype_image,
            "description": attempt.summary or ""
        }


        
        # ============================
        #  SCORE BREAKDOWN
        # ============================
        components = FinancialScoreComponent.objects.filter(
            attempt=attempt
        )
        insights_data = InsightService.generate(attempt.id)


        insights = {item["dimension"]: item["message"] for item in insights_data}

        detailed_findings = DetailedFindingService.generate(attempt)

        #  RECOMMENDATIONS

        recommendations = ReportService._generate_recommendations(components)

        #action plan 
        action_plan_data = ActionPlanService.generate(
            components=components,
            findings=detailed_findings
        )
        
        product_suggestions = ProductSuggestionService.generate(
                findings=detailed_findings
        )

        spending_comp = components.filter(dimension="spending").first()
        score = spending_comp.score if spending_comp else 0

        breakdown_list = []
        for comp in components:
            breakdown_list.append({
                "dimension": comp.dimension,
                "score": comp.score,
                "status": "Healthy" if comp.score > 7 else "Critical",
            })

        # 1. Calculate Financial Split based on Spending Score
        spending_comp = components.filter(dimension="spending").first()
        score = spending_comp.score if spending_comp else 0

        # Logical estimates for the pie chart
        user_needs = 75 - (score * 2.5) 
        user_savings = score * 2.5
        user_wants = 100 - user_needs - user_savings
        
        labels = ['Needs', 'Wants', 'Savings']
        
        # 2. Generate Base64 Charts
        ideal_chart = ReportService.generate_pie_chart_base64([50, 30, 20], labels, "Recommended Split")
        user_chart = ReportService.generate_pie_chart_base64([user_needs, user_wants, user_savings], labels, "Your Split")

        # Get scores for specific dimensions
        spending_score = components.filter(dimension="spending").first().score if components.filter(dimension="spending").exists() else 5
        savings_score = components.filter(dimension="savings").first().score if components.filter(dimension="savings").exists() else 5
        debt_score = components.filter(dimension="debt").first().score if components.filter(dimension="debt").exists() else 5

        # 1. SAVINGS & EMERGENCY FUND LOGIC
        # Map savings score (0-10) to months of buffer (e.g., score 2 = 1 month, score 10 = 6 months)
        emergency_fund_months = max(1, round(savings_score * 0.6))
        
        # 2. DEBT ANALYSIS LOGIC
        # Lower debt score implies higher DTI ratio
        dti_ratio = 60 - (debt_score * 4) 
        debt_list = [
            {"name": "Credit Card", "rate": 36, "action": "Toxic - Clear Immediately"},
            {"name": "Personal Loan", "rate": 14, "action": "High - Consolidate/Prepay"},
            {"name": "Home/Vehicle Loan", "rate": 9, "action": "Managed - Continue EMI"}
        ]

        # 3. RETIREMENT PROJECTION LOGIC
        # Simple projection based on current wellness
        projected = 1.2 + (savings_score * 0.2)
        required = 4.5
        gap = required - projected

        # 4. TAX OPTIMIZATION
        # If behavior/knowledge score is low, assume they haven't optimized 80C
        tax_knowledge_score = components.filter(dimension="knowledge").first().score if components.filter(dimension="knowledge").exists() else 5
        tax_saved = 50000 + (tax_knowledge_score * 10000)
        tax_opportunity = 150000 - tax_saved
        
        # 5. FETCH QUESTIONS & ANSWERS
        # ============================
        answers = attempt.answers.select_related('question', 'selected_option').all()
        questions_by_dim = {}
        for ans in answers:
            q = ans.question
            dim = q.financial_dimension
            
            # Find most common answer
            top_option = UserAnswer.objects.filter(question=q)\
                .values('selected_option__option_text')\
                .annotate(count=Count('selected_option'))\
                .order_by('-count')\
                .first()
            top_answer_text = top_option['selected_option__option_text'] if top_option else "N/A"

            # Find best answer
            best_option = q.options.order_by('-score_value').first()
            best_answer_text = best_option.option_text if best_option else "N/A"
            
            if dim not in questions_by_dim:
                questions_by_dim[dim] = []
                
            questions_by_dim[dim].append({
                "question_text": q.question_text,
                "user_answer": ans.selected_option.option_text if ans.selected_option else "N/A",
                "user_score": int(ans.selected_option.score_value) if ans.selected_option else 0,
                "top_answer": top_answer_text,
                "best_answer": best_answer_text,
                "weight": q.weight
            })

        # 6. SCORE BREAKDOWN (WITH ATTACHED QUESTIONS)
        # ============================================
        dimension_breakdown = []
        for comp in components:
            score = comp.score
            score_99 = round(score * 9.9, 1)
            
            if score_99 >= 80:
                status = "strong"
            elif score_99 >= 60:
                status = "developing"
            elif score_99 >= 40:
                status = "vulnerable"
            elif score_99 >= 20:
                status = "at-risk"
            else:
                status = "critical"
            
            dimension_breakdown.append({
                "dimension": comp.dimension,
                "score": score,
                "score_99": score_99,
                "status": status,
                "insight": insights.get(comp.dimension, ""),
                "questions": questions_by_dim.get(comp.dimension, [])
            })

        score_breakdown = {
            "total_score": attempt.financial_score,
            "total_score_99": int(round((attempt.financial_score / 999.0) * 99)) if attempt.financial_score else 0,
            "rating": ReportService._score_label(attempt.financial_score),
            "dimensions": dimension_breakdown
        }

        # F.I.R.E. Calculations
        monthly_income = (user_profile_data['annual_income'] or 500000) / 12
        monthly_expenses = monthly_income * (user_needs + user_wants) / 100
        fire_amount = monthly_expenses * 12 * 25 # 4% Rule
        current_age = user_profile_data['age'] or 30
        target_age = min(60, current_age + max(5, round(gap * 5)))

        # Final Report Data Dictionary
        report = {
            "report_id": f"{attempt.id:06d}",
            "attempt_id": encode_id(attempt.id),
            "profile_summary": profile_summary,
            "score_breakdown": score_breakdown,
            "recommendations": recommendations,
            "detailed_findings": detailed_findings,
            "action_plan": action_plan_data.get("action_checklist", []),
            "learning_resources": action_plan_data.get("resources", []),
            "product_suggestions": product_suggestions,
            "completed_at": attempt.completed_at,
            
            # Expense Data
            "ideal_chart": ideal_chart,
            "user_chart": user_chart,
            "is_paycheck_to_paycheck": score < 5,
            "needs_percent": round(user_needs, 1),
            "wants_percent": round(user_wants, 1),
            "savings_percent": round(user_savings, 1),

            "emergency_fund_months": emergency_fund_months,
            "dti_ratio": dti_ratio,
            "debt_list": debt_list,
            
            # Insurance & Retirement
            "has_life_ins": True if tax_knowledge_score > 6 else False,
            "health_ins_status": "Comprehensive" if tax_knowledge_score > 7 else "Employer Only",
            "asset_allocation_primary": "Fixed Income" if savings_score < 6 else "Diversified Equity",
            "projected_corpus": round(projected, 2),
            "required_corpus": required,
            "gap": round(gap, 2),
            "suggested_increase": 5000 + (10 - savings_score) * 2000,
            
            # Tax
            "tax_saved": f"{tax_saved:,}",
            "tax_opportunity": f"{tax_opportunity:,}",
            "band_description": ReportService._get_band_description(score_breakdown["rating"]),
            "fire_data": {
                "monthly_expenses": f"{round(monthly_expenses):,}",
                "fire_amount": f"{round(fire_amount):,}",
                "fire_amount_raw": round(fire_amount),
                "fat_fire_amount": f"{round(fire_amount * 1.5):,}",
                "target_age": target_age,
                "fat_fire_target_age": min(65, target_age + 5),
                "monthly_income_support": f"{round(monthly_expenses):,}"
            }
        }

        return report, None


    # INTERNAL HELPERS

    @staticmethod
    def _score_label(score):
        if score >= 800:
            return "Strong"
        elif score >= 600 and score < 800:
            return "Developing"
        elif score >= 400 and score < 600:
            return "Vulnerable"
        elif score >= 200 and score < 400:
            return "At Risk"
        else:
            return "Critical"

    @staticmethod
    def _generate_recommendations(components):
        recommendations = []

        for comp in components:
            dim = comp.dimension
            score = comp.score

            # A. Budgeting, cash flow & spending behaviour
            if dim == "budgeting" and score < 6:
                recommendations.append({
                    "area": "Budgeting & Spending",
                    "message": (
                        "Your spending may be outpacing your income. Try the 50/30/20 rule: "
                        "50% for needs, 30% for wants, and 20% for savings. Tracking expenses "
                        "monthly can significantly improve control."
                    )
                })

            # B. Savings rate, emergency fund & resilience
            if dim == "savings" and score < 6:
                recommendations.append({
                    "area": "Emergency Fund",
                    "message": (
                        "Your savings appear low. Aim to build an emergency fund covering "
                        "at least 6 months of expenses. Start small by saving a fixed amount "
                        "every month."
                    )
                })

            # C. Debt load & credit health
            if dim == "debt" and score < 6:
                recommendations.append({
                    "area": "Debt Management",
                    "message": (
                        "Your debt levels are high. Focus on clearing high-interest loans "
                        "first using the snowball or avalanche method to reduce interest burden."
                    )
                })

            # D. Protection, estate & preparedness
            if dim == "protection" and score < 6:
                recommendations.append({
                    "area": "Insurance & Protection",
                    "message": (
                        "Your financial protection may be insufficient. Ensure you have "
                        "adequate health and term life insurance to safeguard your family "
                        "and finances against unexpected events."
                    )
                })

            # E. Investments, diversification & retirement readiness
            if dim == "investments" and score < 6:
                recommendations.append({
                    "area": "Investments",
                    "message": (
                        "You may be under-invested or insufficiently diversified. Starting "
                        "a monthly SIP in diversified mutual funds can help build long-term "
                        "wealth and improve retirement readiness."
                    )
                })

            # F. Goals, planning & review
            if dim == "goals" and score < 6:
                recommendations.append({
                    "area": "Financial Goals",
                    "message": (
                        "Your financial goals may lack structure or regular review. Defining "
                        "clear, time-bound goals and aligning investments to them can improve "
                        "financial progress."
                    )
                })

            # G. Risk attitude, money personality & behaviour
            if dim == "risk" and score < 4:
                recommendations.append({
                    "area": "Risk Attitude",
                    "message": (
                        "Your risk tolerance appears very low, which may limit long-term returns. "
                        "Consider a small, controlled exposure to growth assets like equity "
                        "to protect against inflation."
                    )
                })

            # H. Financial literacy, confidence & advice-seeking
            if dim == "literacy" and score < 6:
                recommendations.append({
                    "area": "Financial Literacy",
                    "message": (
                        "There are gaps in your financial knowledge. Learning basic concepts "
                        "around savings, investments, insurance, and taxes can help you make "
                        "more confident financial decisions."
                    )
                })

            # I. Stress, emotions & income resilience
            if dim == "stress" and score < 6:
                recommendations.append({
                    "area": "Financial Stability & Stress",
                    "message": (
                        "Financial stress can affect decision-making. Building a stronger "
                        "emergency buffer and simplifying finances can improve confidence "
                        "and reduce anxiety."
                    )
                })
        return recommendations


    @staticmethod
    def _get_band_description(band):
        descriptions = {
            "Strong": "Your financial wellness is in excellent shape. You have established strong habits across budgeting, savings, and investments. Your protection measures are well-aligned with your needs, and you are well-positioned for long-term growth and resilience.",
            "Developing": "You are on the right track towards financial security. While you have solid foundations in place, there are specific areas where optimization could yield significant benefits. Focus on fine-tuning your investment strategy or strengthening your emergency buffer.",
            "Vulnerable": "Your financial situation shows some stability, but you are susceptible to unexpected shocks. Gaps in your savings or insurance coverage create risks that need to be addressed to ensure long-term stability and peace of mind.",
            "At Risk": "Your current financial habits may be leading you towards significant challenges. Immediate intervention in debt management or expense tracking is recommended to prevent further deterioration and start building a more secure future.",
            "Critical": "Your financial health requires urgent attention. High stress levels and potential debt burdens or lack of savings pose a severe risk to your well-being. Prioritize essential financial actions now to stabilize your situation."
        }
        return descriptions.get(band, "Your financial wellness report provides a detailed analysis of your current standing and actionable steps for improvement.")


    @staticmethod
    def generate_pie_chart_base64(sizes, labels, title):
        """Generates a pie chart and returns a base64 string for HTML embedding."""
        colors = ['#27ae60', '#3498db', '#e67e22']  # Needs, Wants, Savings
        fig = plt.figure(figsize=(5, 4))
        plt.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=140, colors=colors, explode=(0.05, 0, 0))
        plt.title(title)
        plt.axis('equal')
        
        buf = io.BytesIO()
        plt.savefig(buf, format='png', bbox_inches='tight')
        plt.close(fig)  # Crucial to prevent memory leaks
        return base64.b64encode(buf.getvalue()).decode('utf-8')