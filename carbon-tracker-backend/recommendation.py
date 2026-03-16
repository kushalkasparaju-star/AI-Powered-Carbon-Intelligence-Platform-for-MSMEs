def recommend_actions(electricity: float, diesel: float, petrol: float, transport: float) -> list[str]:
    """
    Provide sustainability recommendations based on consumption.
    """
    recommendations = []

    if electricity > 700:
        recommendations.append("Use solar panels or energy efficient machines")

    if diesel > 60:
        recommendations.append("Switch to electric vehicles or reduce diesel usage")

    if transport > 300:
        recommendations.append("Optimize logistics routes")

    if petrol > 30:
        recommendations.append("Reduce petrol vehicle usage")

    if not recommendations:
        recommendations.append("Your emission level is optimal")

    return recommendations
