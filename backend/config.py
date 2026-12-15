import secrets
from os import getenv


JWT_SECRET = getenv("NEXHIRE_JWT_SECRET") or secrets.token_hex(32)
JWT_ALGORITHM = getenv("NEXHIRE_JWT_ALGORITHM", "HS256")
JWT_EXPIRE_MINUTES = int(getenv("NEXHIRE_JWT_EXPIRE_MINUTES", "60"))
FRONTEND_ORIGIN = getenv("NEXHIRE_FRONTEND_ORIGIN", "http://localhost:4200")
