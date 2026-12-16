import json


class RestAPI:
    def __init__(self, database=None):
        self.database = database if database is not None else {"users": []}

    def get(self, url, payload=None):
        if payload is not None:
            payload = json.loads(payload)

        if url == "/users":
            if payload and "users" in payload:
                names = payload["users"]
                users = [u for u in self.database["users"] if u["name"] in names]
            else:
                users = list(self.database["users"])
            users.sort(key=lambda u: u["name"])
            return json.dumps({"users": users})
        return json.dumps({})

    def post(self, url, payload=None):
        if payload is not None:
            payload = json.loads(payload)

        if url == "/add":
            name = payload["user"]
            new_user = {
                "name": name,
                "owes": {},
                "owed_by": {},
                "balance": 0.0,
            }
            self.database["users"].append(new_user)
            return json.dumps(new_user)
        elif url == "/iou":
            lender = payload["lender"]
            borrower = payload["borrower"]
            amount = payload["amount"]

            lender_user = None
            borrower_user = None
            for u in self.database["users"]:
                if u["name"] == lender:
                    lender_user = u
                if u["name"] == borrower:
                    borrower_user = u

            # Update lender's owed_by
            if borrower in lender_user["owed_by"]:
                lender_user["owed_by"][borrower] += amount
            else:
                lender_user["owed_by"][borrower] = amount

            # Update borrower's owes
            if lender in borrower_user["owes"]:
                borrower_user["owes"][lender] += amount
            else:
                borrower_user["owes"][lender] = amount

            # Recalculate balances
            lender_user["balance"] = sum(lender_user["owed_by"].values()) - sum(lender_user["owes"].values())
            borrower_user["balance"] = sum(borrower_user["owed_by"].values()) - sum(borrower_user["owes"].values())

            # Clean up: remove zero or negative entries
            for u in [lender_user, borrower_user]:
                for key in list(u["owed_by"].keys()):
                    if u["owed_by"][key] <= 0:
                        del u["owed_by"][key]
                for key in list(u["owes"].keys()):
                    if u["owes"][key] <= 0:
                        del u["owes"][key]

            users = sorted([lender_user, borrower_user], key=lambda u: u["name"])
            return json.dumps({"users": users})
        return json.dumps({})
