from app.api import wallets, sanctions, fiat, reports

all_routers = [wallets.router, sanctions.router, fiat.router, reports.router]
