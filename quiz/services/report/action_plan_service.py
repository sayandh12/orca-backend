class ActionPlanService:
    """
    Generates a prioritized action checklist and learning resources
    based on findings (answer-based, not score-based)
    """

    @staticmethod
    def generate(components, findings):
        actions = []
        resources = []

        # Convert findings into quick lookup (findings already use standardized keys from DetailedFindingService)
        finding_dims = {f["dimension"] for f in findings}

        for comp in components:
            dim = comp.dimension
            # Standardize dim for comparison
            std_dim = dim
            if dim == "saving": std_dim = "savings"
            if dim == "insurance": std_dim = "protection"
            if dim == "investing": std_dim = "investments"
            if dim in ["spending", "behavior", "budgeting"]: std_dim = "budgeting"
            if dim in ["literacy", "knowledge"]: std_dim = "literacy"

            # 🔴 SAVINGS
            if std_dim == "savings" and "savings" in finding_dims:
                actions.append({
                    "step": "Build an emergency fund",
                    "action": (
                        "Start saving regularly to build an emergency fund "
                        "covering at least 6 months of expenses."
                    ),
                    "timeline": "Next 6 months"
                })
                resources.append({
                    "title": "How to build an emergency fund",
                    "type": "article",
                    "link": "/learn/emergency-fund"
                })

            # 🔴 PROTECTION (Insurance + preparedness)
            if std_dim == "protection" and "protection" in finding_dims:
                actions.append({
                    "step": "Strengthen financial protection",
                    "action": (
                        "Ensure you have adequate health and life insurance, "
                        "and review nominees or estate arrangements if needed."
                    ),
                    "timeline": "Before year-end"
                })
                resources.append({
                    "title": "Insurance & financial protection basics",
                    "type": "video",
                    "link": "/learn/insurance-basics"
                })

            # 🔴 DEBT
            if std_dim == "debt" and "debt" in finding_dims:
                actions.append({
                    "step": "Reduce high-interest debt",
                    "action": (
                        "Focus on paying off credit card balances and "
                        "high-interest loans using a structured repayment strategy."
                    ),
                    "timeline": "Next 3–6 months"
                })
                resources.append({
                    "title": "Smart ways to get out of debt",
                    "type": "article",
                    "link": "/learn/debt-management"
                })

            # 🔴 INVESTMENTS
            if std_dim == "investments" and "investments" in finding_dims:
                actions.append({
                    "step": "Start investing consistently",
                    "action": (
                        "Begin a monthly SIP in diversified mutual funds "
                        "to build long-term wealth and beat inflation."
                    ),
                    "timeline": "Next month"
                })
                resources.append({
                    "title": "Beginner’s guide to SIP investing",
                    "type": "calculator",
                    "link": "/tools/sip-calculator"
                })

            # 🔴 BUDGETING
            if std_dim == "budgeting" and "budgeting" in finding_dims:
                actions.append({
                    "step": "Improve spending discipline",
                    "action": (
                        "Track expenses regularly and reduce impulsive spending "
                        "to improve monthly cash flow and savings."
                    ),
                    "timeline": "Immediately"
                })
                resources.append({
                    "title": "50/30/20 budgeting rule",
                    "type": "article",
                    "link": "/learn/budgeting-basics"
                })

            # 🔴 RISK
            if std_dim == "risk" and "risk" in finding_dims:
                actions.append({
                    "step": "Align investments with risk tolerance",
                    "action": (
                        "Review how you react to market ups and downs and "
                        "adjust your investment approach to match your comfort level."
                    ),
                    "timeline": "Next 3 months"
                })
                resources.append({
                    "title": "Understanding investment risk",
                    "type": "video",
                    "link": "/learn/risk-appetite"
                })

            # 🔴 LITERACY
            if std_dim == "literacy" and "literacy" in finding_dims:
                actions.append({
                    "step": "Improve financial literacy",
                    "action": (
                        "Build understanding of core topics like investing, insurance, "
                        "taxes, and personal finance to make confident decisions."
                    ),
                    "timeline": "Ongoing"
                })
                resources.append({
                    "title": "Personal finance basics",
                    "type": "course",
                    "link": "/learn/finance-basics"
                })

            # 🔴 GOALS
            if std_dim == "goals" and "goals" in finding_dims:
                actions.append({
                    "step": "Define and review financial goals",
                    "action": (
                        "Set clear financial goals with timelines and "
                        "review them periodically to stay on track."
                    ),
                    "timeline": "Next 1–2 months"
                })
                resources.append({
                    "title": "Goal-based financial planning",
                    "type": "article",
                    "link": "/learn/goal-planning"
                })

            # 🔴 STRESS
            if std_dim == "stress" and "stress" in finding_dims:
                actions.append({
                    "step": "Reduce financial stress",
                    "action": (
                        "Address the biggest sources of financial pressure "
                        "by improving planning, protection, and income resilience."
                    ),
                    "timeline": "Ongoing"
                })
                resources.append({
                    "title": "Managing financial stress",
                    "type": "article",
                    "link": "/learn/financial-stress"
                })

        return {
            "action_checklist": actions,
            "resources": resources
        }
