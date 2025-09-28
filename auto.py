class Auto:
    def __init__(self, name, price, release_date, mileage, owner_number, fee_per_year, condition, PTS,
                 customs_status, configuration, engine_capacity, engine_power, engine_gas,
                 drive, body, color, seller_description, wheel_side=None):
        self.name = name
        self.price = price
        self.release_date = release_date
        self.mileage = mileage
        self.owner_number = owner_number
        self.fee_per_year = fee_per_year
        self.condition = condition
        self.PTS = PTS
        self.customs_status = customs_status
        self.configuration = configuration
        self.engine_capacity = engine_capacity
        self.engine_power = engine_power
        self.engine_gas = engine_gas
        self.auto_drive = drive
        self.auto_body = body
        self.color = color
        self.seller_description = seller_description
        self.wheel_side = wheel_side
