class Config:
    DEBUG = False
    TESTING = False

class DevelopmentConfig(Config):
    DATABASE = "recipes_dev.db"
    DEBUG = True
    TESTING = False

class TestingConfig(Config):
    DATABASE = "recipes_test.db"
    DEBUG = False
    TESTING = True

class ProductionConfig(Config):
    DATABASE = "recipes_prod.db"
    DEBUG = False
    TESTING = False