FAIRY = {
    "Health" : 100,
    "Speed" : 5,
    "Damage" : 10,
    "Amount" : 20,
    "Pattern" : "Figure8",
    "PatternSpeed" : 0.6,
    "ShotPattern" : "Fan",
    "ShotArgs" : {"count": 5, "speed": 150, "spread": 60},
    "ShotInterval" : 2000,
    "Projectile" : "Basic",
    "Sprite" : "enemy_sprite_sheet.png",
    "DrawSize" : 1,
}

EYEMAN = {
    "Health" : 100,
    "Speed" : 5,
    "Damage" : 10,
    "Amount" : 20,
    "Pattern" : "Figure8",
    "PatternSpeed" : 0.6,
    "ShotPattern" : "AimedVolley",
    "ShotArgs" : {"count": 5, "speed": 140, "spread": 20, "delay": 100},
    "ShotInterval" : 2500,
    "Projectile" : "Basic",
    "Sprite" : "Beholder.png",
    "DrawSize" : 1.5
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