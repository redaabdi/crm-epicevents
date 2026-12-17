from database import Base, engine
import models.models  # importer les modèles les enregistre dans Base

# Créer les tables (celles qui existent déjà sont laissées telles quelles)
Base.metadata.create_all(engine)

print("Tables créés.")
