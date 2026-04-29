class BudgetAgent:
    def optimize_tests(self, recommended_tests: list, user_budget: float = None) -> dict:
        """Filter recommended tests so the total cost is within the user's budget."""
        
        essential_tests = [t for t in recommended_tests if t["type"] == "essential"]
        optional_tests = [t for t in recommended_tests if t["type"] == "optional"]
        
        # Sort by cost ascending so we can fit more tests
        essential_tests.sort(key=lambda x: x["cost"])
        optional_tests.sort(key=lambda x: x["cost"])
        
        final_essential = []
        final_optional = []
        current_total = 0.0
        
        if user_budget is None:
            final_essential = essential_tests
            final_optional = optional_tests
            current_total = sum(t["cost"] for t in essential_tests + optional_tests)
            remaining_budget = None
        else:
            # Try to fit essential tests first
            for test in essential_tests:
                if current_total + test["cost"] <= user_budget:
                    final_essential.append(test)
                    current_total += test["cost"]
                    
            # If there's still budget, try to fit optional tests
            for test in optional_tests:
                if current_total + test["cost"] <= user_budget:
                    final_optional.append(test)
                    current_total += test["cost"]
            remaining_budget = user_budget - current_total
                
        return {
            "essential": final_essential,
            "optional": final_optional,
            "total_cost": current_total,
            "remaining_budget": remaining_budget
        }
