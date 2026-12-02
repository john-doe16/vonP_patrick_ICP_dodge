FAIRY = {
    "Health" : 100,
    "Speed" : 5,
    "Damage" : 10,
    "Amount" : 20,
    "Pattern" : "Circle",
    "ShotPattern" : "Fan",
    "Projectile" : "Basic"
}

CROW = {
    "Health" : 1000,
    "Pattern" : "Figure8",
    "PatternSpeed" : 0.6,
    "Phases" : {
        1 : {
            # count=12, speed=150, offset=0, spacing=15, speed_step=0)
            "ShotPattern" : "Ring",
            "ShotArgs" : {"count": 15, "speed": 300, "delay" : 40},
            "ShotInterval" : 1300
        },
    }
}