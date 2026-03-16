EMISSION_FACTORS = {
    "electricity": 0.82,   # kg CO2 per kWh
    "diesel": 2.68,        # kg CO2 per litre
    "petrol": 2.31,        # kg CO2 per litre
    "transport": 0.12      # kg CO2 per km
}

def calculate_emissions(electricity_kwh: float, diesel_litre: float, petrol_litre: float, transport_km: float) -> dict:
    """
    Calculate emissions based on consumption factors.
    """
    electricity_emission = electricity_kwh * EMISSION_FACTORS["electricity"]
    diesel_emission = diesel_litre * EMISSION_FACTORS["diesel"]
    petrol_emission = petrol_litre * EMISSION_FACTORS["petrol"]
    transport_emission = transport_km * EMISSION_FACTORS["transport"]

    total_emission = (
        electricity_emission +
        diesel_emission +
        petrol_emission +
        transport_emission
    )

    return {
        "electricity_emission": electricity_emission,
        "diesel_emission": diesel_emission,
        "petrol_emission": petrol_emission,
        "transport_emission": transport_emission,
        "total_emission": total_emission
    }
