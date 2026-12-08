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
            "ShotPattern" : "Ring",
            "ShotArgs" : {"count": 10, "speed": 100},
            "ShotInterval" : 1300
        },
        2 : {
            "ShotPattern" : "Fan",
            "ShotArgs" : {"count": 5, "speed": 100},
            "ShotInterval" : 1300
        },
    }
}