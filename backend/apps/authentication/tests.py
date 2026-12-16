import json
import uuid
from django.test import TestCase, Client


class AgroTrackEndToEndAPITest(TestCase):
    def setUp(self):
        self.client = Client()

    def test_full_saas_auth_and_sync_flow(self):
        # 1. Healthcheck
        res = self.client.get("/api/v1/healthcheck")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["status"], "ok")

        # 2. Protected route rejects unauthenticated access
        res = self.client.get("/api/v1/animals")
        self.assertEqual(res.status_code, 401)

        # 3. Register Farm + Owner
        res = self.client.post(
            "/api/v1/auth/register",
            data=json.dumps({
                "farm_name": "Fazenda Teste Huíla",
                "province": "Huíla",
                "phone": "+244923000111",
                "owner_name": "Manuel Luemba",
                "email": "manuel@fazenda.ao",
                "password": "Password123!",
            }),
            content_type="application/json",
        )
        self.assertEqual(res.status_code, 201, res.content)
        data = res.json()
        self.assertIn("access", data)
        self.assertEqual(data["tenant"]["name"], "Fazenda Teste Huíla")

        # 4. Login with email
        res = self.client.post(
            "/api/v1/auth/login",
            data=json.dumps({
                "username": "manuel@fazenda.ao",
                "password": "Password123!",
            }),
            content_type="application/json",
        )
        self.assertEqual(res.status_code, 200, res.content)
        token = res.json()["access"]
        headers = {"HTTP_AUTHORIZATION": f"Bearer {token}"}

        # 5. Auth /me
        res = self.client.get("/api/v1/auth/me", **headers)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["user"]["email"], "manuel@fazenda.ao")

        # 6. Sync Animal
        animal_uuid = str(uuid.uuid4())
        res = self.client.post(
            "/api/v1/animals/sync",
            data=json.dumps({
                "client_uuid": animal_uuid,
                "tag_number": "AO-001",
                "species_name": "Bovino",
                "breed_name": "Brahman",
                "gender": "M",
                "birth_date": "2025-01-15",
            }),
            content_type="application/json",
            **headers,
        )
        self.assertEqual(res.status_code, 201, res.content)

        # 7. Sync Weight with ECC
        res = self.client.post(
            "/api/v1/weighing/sync",
            data=json.dumps({
                "animal_uuid": animal_uuid,
                "weight": "420.50",
                "date": "2026-12-01",
                "ecc": 4,
                "notes": "Bom acabamento",
            }),
            content_type="application/json",
            **headers,
        )
        self.assertEqual(res.status_code, 200, res.content)

        # 8. Sync Health
        res = self.client.post(
            "/api/v1/health/sync",
            data=json.dumps({
                "animal_uuid": animal_uuid,
                "type": "Vacina",
                "name": "Febre Aftosa",
                "date": "2026-12-01",
            }),
            content_type="application/json",
            **headers,
        )
        self.assertEqual(res.status_code, 200, res.content)

        # 9. Sync Reproduction
        res = self.client.post(
            "/api/v1/reproduction/sync",
            data=json.dumps({
                "animal_uuid": animal_uuid,
                "type": "Cobrição Natural",
                "date": "2026-12-01",
                "status": "Pendente",
            }),
            content_type="application/json",
            **headers,
        )
        self.assertEqual(res.status_code, 200, res.content)

        # 10. Sync Finance
        res = self.client.post(
            "/api/v1/finances/sync",
            data=json.dumps({
                "type": "Receita",
                "category": "Venda de Animais",
                "amount": "1500000.00",
                "date": "2026-12-01",
                "description": "Lote Natal",
            }),
            content_type="application/json",
            **headers,
        )
        self.assertEqual(res.status_code, 200, res.content)

        # 11. Sync Inventory
        res = self.client.post(
            "/api/v1/inventory/sync",
            data=json.dumps({
                "name": "Vacina Aftosa",
                "category": "Vacina",
                "quantity": "100",
                "unit": "Doses",
            }),
            content_type="application/json",
            **headers,
        )
        self.assertEqual(res.status_code, 200, res.content)

        # 12. Sync MarketLot
        res = self.client.post(
            "/api/v1/sales/lots/sync",
            data=json.dumps({
                "name": "Carrinha Dezembro",
                "date": "2026-12-15",
                "status": "Planeado",
                "animal_uuids": [animal_uuid],
                "price_per_kg": "4500",
                "buyer": "Talho Central",
            }),
            content_type="application/json",
            **headers,
        )
        self.assertEqual(res.status_code, 200, res.content)

        # 13. Sync Location
        res = self.client.post(
            "/api/v1/tenants/locations/sync",
            data=json.dumps({
                "name": "Piquete Norte",
                "type": "Piquete",
                "capacity": 80,
                "status": "Ativo",
            }),
            content_type="application/json",
            **headers,
        )
        self.assertEqual(res.status_code, 200, res.content)
