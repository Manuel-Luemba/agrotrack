import json
import uuid
from django.test import TestCase, Client as TestClient


class DeliveryNotesAPITest(TestCase):
    def setUp(self):
        self.client = TestClient()
        # Registar Fazenda A
        res_a = self.client.post(
            "/api/v1/auth/register",
            data=json.dumps({
                "farm_name": "Fazenda Sul A",
                "province": "Huíla",
                "owner_name": "Gestor A",
                "email": "a@fazenda.ao",
                "password": "Password123!",
            }),
            content_type="application/json",
        )
        self.assertEqual(res_a.status_code, 201)
        self.headers_a = {"HTTP_AUTHORIZATION": f"Bearer {res_a.json()['access']}"}

        # Registar Fazenda B (para testar isolamento multi-tenant)
        res_b = self.client.post(
            "/api/v1/auth/register",
            data=json.dumps({
                "farm_name": "Fazenda Norte B",
                "province": "Malanje",
                "owner_name": "Gestor B",
                "email": "b@fazenda.ao",
                "password": "Password123!",
            }),
            content_type="application/json",
        )
        self.assertEqual(res_b.status_code, 201)
        self.headers_b = {"HTTP_AUTHORIZATION": f"Bearer {res_b.json()['access']}"}

    def test_delivery_note_sync_sign_and_tenant_isolation(self):
        # 1. Criar animal na Fazenda A
        animal_uuid = str(uuid.uuid4())
        res_animal = self.client.post(
            "/api/v1/animals/sync",
            data=json.dumps({
                "client_uuid": animal_uuid,
                "tag_number": "BOI-900",
                "gender": "M",
                "species_name": "Bovino",
                "breed_name": "Nelore",
            }),
            content_type="application/json",
            **self.headers_a,
        )
        self.assertEqual(res_animal.status_code, 201)

        # 2. Criar Guia de Entrega pendente (sem assinatura)
        delivery_uuid = str(uuid.uuid4())
        res_create = self.client.post(
            "/api/v1/sales/deliveries/sync",
            data=json.dumps({
                "client_uuid": delivery_uuid,
                "client_name": "Talho Central Lubango",
                "client_nif": "5401234567",
                "client_phone": "+244923111222",
                "destination": "Lubango - Mercado Municipal",
                "notes": "Entrega de manhã",
                "items": [
                    {
                        "animal_uuid": animal_uuid,
                        "animal_tag": "BOI-900",
                        "sale_weight": "480.50",
                        "price_per_kg": "4200.00",
                    }
                ],
            }),
            content_type="application/json",
            **self.headers_a,
        )
        self.assertEqual(res_create.status_code, 201, res_create.content)
        created = res_create.json()
        self.assertTrue(created["number"].startswith("GE-"))
        self.assertFalse(created["is_signed"])
        self.assertAlmostEqual(created["total_weight"], 480.50, places=2)
        self.assertAlmostEqual(created["total_amount"], 480.50 * 4200.00, places=2)

        # 3. Isolamento Multi-Tenant: Fazenda B não vê a guia da Fazenda A
        res_list_b = self.client.get("/api/v1/sales/deliveries", **self.headers_b)
        self.assertEqual(res_list_b.status_code, 200)
        self.assertEqual(len(res_list_b.json()), 0)

        # 4. Assinar digitalmente a guia com PNG base64
        fake_png = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
        res_sign = self.client.post(
            f"/api/v1/sales/deliveries/{delivery_uuid}/sign",
            data=json.dumps({
                "signature_data": fake_png,
                "signer_name": "António Mendes (Gerente Talho)",
                "notes": "Recebido em perfeitas condições",
            }),
            content_type="application/json",
            **self.headers_a,
        )
        self.assertEqual(res_sign.status_code, 200, res_sign.content)
        signed = res_sign.json()
        self.assertTrue(signed["is_signed"])
        self.assertEqual(signed["signer_name"], "António Mendes (Gerente Talho)")
        self.assertEqual(signed["signature_data"], fake_png)
        self.assertIsNotNone(signed["signed_at"])

        # 5. Guia assinada é prova legal imutável — não pode ser apagada
        res_del = self.client.delete(
            f"/api/v1/sales/deliveries/{delivery_uuid}",
            **self.headers_a,
        )
        self.assertEqual(res_del.status_code, 400)
