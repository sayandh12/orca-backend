from quiz.models import FinancialScoreComponent, UserQuizAttempt

class InsightService:
    @staticmethod
    def generate(attempt_id):
        insights = []
        components = FinancialScoreComponent.objects.filter(attempt_id=attempt_id)

        # Structure: (Strong, Average, Weak)
        messages = {
            'spending': (
                "Your spending is well-managed.", 
                "Your spending is stable, but could be optimized.", 
                "Watch out for impulsive spending and high overheads."
            ),
            'saving': (
                "You have a robust saving strategy.", 
                "You're saving, but your emergency fund might be thin.", 
                "Consider increasing your monthly savings immediately."
            ),
            'investing': (
                "You are building wealth effectively.", 
                "You have the basics down, now aim for better diversification.", 
                "Start with diversified, low-risk investments to grow your wealth."
            ),
            'risk': (
                "You manage risk like a pro.", 
                "Your risk approach is cautious; ensure it aligns with your goals.", 
                "Evaluate if your high risk aversion is slowing your long-term growth."
            ),
            'debt': (
                "You are in control of your liabilities.", 
                "Your debt is manageable, but try to avoid new high-interest loans.", 
                "Focus on clearing high-interest debt using the snowball method."
            ),
            'insurance': (
                "Your protection plan is comprehensive.", 
                "You have basic coverage, but check if the sum assured is enough.", 
                "Check for critical gaps in your health or life coverage."
            ),
            'knowledge': (
                "Your financial literacy is high.", 
                "You understand the basics; time to look into tax-efficient strategies.", 
                "Invest time in learning fundamental financial concepts."
            ),
            'behavior': (
                "Your financial discipline is excellent.", 
                "You're consistent, but need to write down your long-term goals.", 
                "Work on building consistent habits like monthly tracking."
            )
        }

        for comp in components:
            # Default fallback if dimension is missing from messages
            strong, average, weak = messages.get(comp.dimension, ("Good work.", "Doing okay.", "Needs focus."))
            
            # Logic based on your 10-point scale
            if comp.score >= 8.5:
                msg = strong
            elif comp.score >= 7:
                msg = average
            else:
                msg = weak

            insights.append({
                "dimension": comp.dimension,
                "message": msg,
            })
            
        return insights