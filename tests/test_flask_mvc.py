import os
import sys
from tempfile import TemporaryDirectory
import sqlite3
import unittest
import logging
from pathlib import Path
from unittest.mock import patch


DEMO_ROOT = Path(__file__).resolve().parents[1] / 'python' / 'Flask_MVC' / 'Demo1'
sys.path.insert(0, str(DEMO_ROOT))

from app import create_app
from app.config import ProductionConfig
from app.models.model import ExampleModel
from manager import valid_port


class FlaskTemplateTests(unittest.TestCase):
    def test_testing_app_routes(self):
        app = create_app('app.config.TestingConfig')
        client = app.test_client()

        self.assertEqual(client.get('/').status_code, 200)
        response = client.get('/api/health')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()['status'], 'healthy')
        self.assertEqual(client.get('/missing').status_code, 404)
        self.assertEqual(app.logger.level, logging.INFO)

    def test_factory_reads_current_environment_and_closes_its_own_log(self):
        from app.config import DevelopmentConfig
        with TemporaryDirectory() as tmp:
            class Local(DevelopmentConfig):
                LOG_DIR = tmp

            logger = logging.getLogger("app")
            marker = logging.NullHandler()
            logger.addHandler(marker)
            self.addCleanup(logger.removeHandler, marker)
            with patch.dict(os.environ, {"LOG_DIR": tmp, "EXAMPLE_DB": str(Path(tmp) / "first.db")}):
                first = create_app(Local)
                self.assertIn(marker, first.logger.handlers)
                self.assertEqual(first.config["EXAMPLE_DB"], os.environ["EXAMPLE_DB"])
                file_log = next(h for h in logger.handlers if isinstance(h, logging.FileHandler))
                os.environ["EXAMPLE_DB"] = str(Path(tmp) / "second.db")
                second = create_app(Local)
                self.assertEqual(second.config["EXAMPLE_DB"], os.environ["EXAMPLE_DB"])
                self.assertIsNone(file_log.stream)
                self.assertNotEqual(first.config["EXAMPLE_DB"], second.config["EXAMPLE_DB"])
            testing = create_app("app.config.TestingConfig")
            self.assertIn(marker, testing.logger.handlers)
            self.assertFalse(any(isinstance(h, logging.FileHandler) for h in testing.logger.handlers))

    def test_production_instances_do_not_reuse_an_earlier_environment(self):
        class Server(ProductionConfig):
            LOG_DIR = None

        with patch.dict(os.environ, {"SECRET_KEY": "example", "DATABASE_URL": "example", "LOG_DIR": ""}):
            app = create_app(Server)
            self.assertEqual(app.config["SECRET_KEY"], "example")
            os.environ["SECRET_KEY"] = " "
            with self.assertRaisesRegex(RuntimeError, "SECRET_KEY"):
                create_app(Server)

    @patch.dict(os.environ, {}, clear=True)
    def test_production_requires_secret_and_database(self):
        with patch.object(ProductionConfig, 'SECRET_KEY', None), patch.object(
            ProductionConfig, 'SQLALCHEMY_DATABASE_URI', None
        ):
            with self.assertRaisesRegex(RuntimeError, 'SECRET_KEY'):
                create_app(ProductionConfig)

    def test_model_round_trip(self):
        model = ExampleModel.from_dict({'id': 7, 'name': 'sample'})
        self.assertEqual(model.to_dict(), {'id': 7, 'name': 'sample'})

    def test_port_validation(self):
        self.assertEqual(valid_port('8080'), 8080)
        with self.assertRaises(Exception):
            valid_port('70000')

    def test_json_method_error_preserves_allow_header(self):
        client = create_app("app.config.TestingConfig").test_client()
        response = client.post("/api/health")
        self.assertEqual(response.status_code, 405)
        self.assertEqual(response.get_json()["error"], "Method Not Allowed")
        self.assertIn("GET", response.allow)
        self.assertNotIn("POST", response.allow)

    @patch.dict(os.environ, {}, clear=True)
    def test_blank_production_values_are_rejected(self):
        with patch.object(ProductionConfig, "SECRET_KEY", "   "), patch.object(
            ProductionConfig, "SQLALCHEMY_DATABASE_URI", " "
        ):
            with self.assertRaisesRegex(RuntimeError, "SECRET_KEY.*DATABASE"):
                create_app(ProductionConfig)


class PersistenceTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "demo.db"
        self.app = self.factory(self.path)
        self.client = self.app.test_client()

    def factory(self, path):
        from app.config import TestingConfig

        class Local(TestingConfig):
            EXAMPLE_DB = str(path)

        return create_app(Local)

    def init(self, app=None):
        result = (app or self.app).test_cli_runner().invoke(args=["init-example-db"])
        self.assertEqual(result.exit_code, 0, result.output)
        self.assertIn("ready", result.output)

    def test_opt_in_and_read_before_init(self):
        standard = create_app("app.config.TestingConfig")
        self.assertEqual(standard.test_client().get("/api/examples").status_code, 404)
        self.assertEqual(self.client.get("/api/examples").status_code, 503)
        self.assertFalse(self.path.exists())

    def test_round_trip_and_pagination(self):
        self.init()
        for name in (" A'  ", "你好", "Third"):
            r = self.client.post("/api/examples", json={"name": name})
            self.assertEqual(r.status_code, 201)
            self.assertEqual(self.client.get(r.location).json, r.json)
            self.assertEqual(r.json["name"], name.strip())
        self.init()
        batch = self.client.get("/api/examples?limit=2").json
        self.assertEqual(batch["next_after"], 2)
        self.assertEqual([item["id"] for item in batch["items"]], [1, 2])
        other = self.factory(self.path).test_client()
        second = other.get("/api/examples?limit=2&after=2").json
        self.assertEqual(second, {"items": [{"id": 3, "name": "Third"}], "next_after": None})
        self.assertEqual(other.get("/api/examples/20").status_code, 404)
        self.assertEqual(other.post("/api/examples", json={"name": "你好"}).status_code, 409)

    def test_invalid_requests_cannot_write(self):
        self.init()
        for data in ([], {}, {"name": 11}, {"name": "  "}, {"name": "x" * 81},
                     {"name": "a", "id": 7}, {"name": "\x00"}):
            r = self.client.post("/api/examples", json=data)
            self.assertEqual(r.status_code, 422, r.data)
            self.assertIn("error", r.json)
        for suffix in ("?after=-1", "?limit=0", "?limit=101", "?after=x", "?after=" + "9" * 100):
            self.assertEqual(self.client.get("/api/examples" + suffix).status_code, 400)
        self.assertEqual(self.client.get("/api/examples/" + "9" * 100).status_code, 404)
        bad = self.client.post("/api/examples", data="not json")
        self.assertEqual(bad.status_code, 415)
        self.assertTrue(bad.is_json)
        self.assertEqual(self.client.get("/api/examples").json["items"], [])

    def test_separate_apps_and_teardown(self):
        self.init()
        other = self.factory(self.path.with_name("other.db"))
        self.init(other)
        other.test_client().post("/api/examples", json={"name": "other"})
        self.assertEqual(self.client.get("/api/examples").json["items"], [])
        from app.example_db import connection
        with self.app.app_context():
            db = connection()
            self.assertIs(connection(), db)
        with self.assertRaises(sqlite3.ProgrammingError):
            db.execute("SELECT 1")

    def test_production_never_registers_demo_writes(self):
        from app.config import TestingConfig

        class Deployment(TestingConfig):
            ENV = "production"
            EXAMPLE_DB = str(self.path)

        app = create_app(Deployment)
        self.assertEqual(app.test_client().post("/api/examples", json={"name": "a"}).status_code, 404)
        self.assertNotIn("init-example-db", app.cli.commands)


if __name__ == '__main__':
    unittest.main()
