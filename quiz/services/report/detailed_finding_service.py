from quiz.models import UserAnswer


class DetailedFindingService:
    """
    Generates narrative findings based on user's actual answers
    """

    @staticmethod
    def generate(attempt):
        findings = []

        answers = UserAnswer.objects.select_related(
            "question",
            "selected_option"
        ).filter(attempt=attempt)

        for ans in answers:
            q = ans.question
            opt = ans.selected_option

            if not opt:
                continue

            dim = q.financial_dimension
            text = opt.option_text.lower()
            
            # Standardize dimension for logic
            std_dim = dim
            if dim == "saving": std_dim = "savings"
            if dim == "insurance": std_dim = "protection"
            if dim == "investing": std_dim = "investments"
            if dim in ["spending", "behavior", "budgeting"]: std_dim = "budgeting"
            if dim in ["literacy", "knowledge"]: std_dim = "literacy"

            # INSURANCE
            if std_dim == "protection" and "no" in text:
                if "health" in q.question_text.lower():
                    findings.append({
                        "dimension": "protection",
                        "severity": "high",
                        "message": (
                            "You indicated that you do not have insurance coverage. "
                            "This could put you at financial risk during medical or life emergencies."
                        )
                    })
            #  DEBT 
            elif std_dim == "debt":
                if "miss" in text:
                    findings.append({
                        "dimension": "debt",
                        "severity": "critical",
                        "message": "Missing debt repayments can severely damage your credit score and lead to legal complications. Prioritize these immediately."
                    })
                elif "struggle" in text or "difficult" in text:
                    findings.append({
                        "dimension": "debt",
                        "severity": "high",
                        "message": "Feeling burdened by debt often leads to high-interest accumulation. Consider the debt avalanche or snowball method to regain control."
                    })

            #  RISK
            elif std_dim == "risk" and "sell" in text:
                findings.append({
                    "dimension": "risk",
                    "severity": "medium",
                    "message": (
                        "You appear to have a low tolerance for investment risk. "
                        "Being overly conservative may limit long-term wealth growth."
                    )
                })

            #  SAVING
            elif std_dim == "savings" and (
                text.strip().startswith("0–10") or text.lower() == "rarely"
            ):
                findings.append({
                    "dimension": "savings",
                    "severity": "medium",
                    "message": (
                        "Your savings rate appears to be low. "
                        "This may make it harder to handle unexpected expenses or future goals."
                    )
                })

            # INVESTMENTS
            elif std_dim == "investments":
                if "not" in text or "never" in text:
                    findings.append({
                        "dimension": "investments",
                        "severity": "medium",
                        "message": (
                            "You indicated limited participation in investments. "
                            "Without investing, it may be difficult to grow wealth "
                            "and beat inflation over time."
                        )
                    })

            # LITERACY
            elif std_dim == "literacy":
                if "confuse" in text or "overwhelm" in text or "not at all" in text:
                    findings.append({
                        "dimension": "literacy",
                        "severity": "medium",
                        "message": (
                            "Your answers suggest low confidence in financial knowledge, "
                            "which may make financial decisions feel unclear or stressful."
                        )
                    })

            # STRESS
            elif std_dim == "stress":
                if "often" in text or "almost" in text or "worse" in text:
                    findings.append({
                        "dimension": "stress",
                        "severity": "high",
                        "message": (
                            "Your responses indicate elevated financial stress. "
                            "Ongoing money-related stress can affect decision-making and well-being."
                        )
                    })
            
            # BUDGETING
            elif std_dim == "budgeting":
                if "impulse" in text or "beyond" in text:
                    findings.append({
                        "dimension": "budgeting",
                        "severity": "medium",
                        "message": (
                            "Your responses suggest impulsive or uncontrolled spending habits, "
                            "which may negatively affect monthly cash flow and savings."
                        )
                    })
            
            # GOALS
            elif std_dim == "goals":
                if "no" in text or "vague" in text or "rarely" in text or "almost never" in text:
                    findings.append({
                        "dimension": "goals",
                        "severity": "medium",
                        "message": (
                            "You appear to lack clearly defined financial goals or regular financial reviews. "
                            "Without specific goals and periodic check-ins, it becomes harder to track progress "
                            "and make intentional financial decisions."
                        )
                    })

        return findings
