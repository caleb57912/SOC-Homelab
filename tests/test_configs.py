import configparser
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPLUNK = ROOT / "siem/splunk"
TA = SPLUNK / "apps/TA-soc-homelab/default"
LINUX = ROOT / "scripts/deployment/linux"


def read_conf(path):
    text = re.sub(r"\\\n", " ", path.read_text(encoding="utf-8"))
    parser = configparser.RawConfigParser(delimiters=("=",), comment_prefixes=("#",), strict=True)
    parser.optionxform = str
    parser.read_string(text)
    return parser


class SplunkConfigs(unittest.TestCase):
    def test_every_conf_file_parses_without_duplicates(self):
        files = [*SPLUNK.rglob("*.conf"), *(ROOT / "detections/splunk").glob("*.conf")]
        self.assertTrue(files)
        for path in files:
            with self.subTest(file=path.name):
                self.assertTrue(read_conf(path).sections())

    def test_scheduled_searches_have_a_search_and_a_schedule(self):
        for path in [*(SPLUNK / "saved-searches").glob("*.conf"), *(ROOT / "detections/splunk").glob("*.conf")]:
            conf = read_conf(path)
            for name in conf.sections():
                with self.subTest(search=name):
                    self.assertTrue(conf[name]["search"].strip())
                    self.assertEqual(len(conf[name]["cron_schedule"].split()), 5)

    def test_transforms_named_in_props_exist(self):
        props, transforms = read_conf(TA / "props.conf"), read_conf(TA / "transforms.conf")
        for sourcetype in props.sections():
            for key, value in props[sourcetype].items():
                if key.startswith("TRANSFORMS"):
                    for name in re.split(r"[,\s]+", value.strip()):
                        self.assertIn(name, transforms.sections())

    def test_sensor_sourcetypes_have_parsing(self):
        inputs = read_conf(SPLUNK / "deployment-apps/soc_sensor_inputs/local/inputs.conf")
        props = read_conf(TA / "props.conf")
        for monitor in inputs.sections():
            with self.subTest(monitor=monitor):
                self.assertIn(inputs[monitor]["sourcetype"], props.sections())

    def test_install_script_and_repo_list_the_same_zeek_logs(self):
        script = (LINUX / "configure-sensor-ingest.sh").read_text(encoding="utf-8")
        in_script = set(re.search(r'^ZEEK_LOGS="([^"]+)"', script, re.M).group(1).split())
        props = read_conf(TA / "props.conf")
        in_repo = {name.split(":", 1)[1] for name in props.sections() if name.startswith("zeek:")}
        self.assertEqual(in_script, in_repo)

    def test_server_classes_point_at_real_apps(self):
        conf = read_conf(SPLUNK / "serverclass/serverclass.conf")
        apps = [name.rsplit(":", 1)[1] for name in conf.sections() if ":app:" in name]
        self.assertTrue(apps)
        for app in apps:
            with self.subTest(app=app):
                self.assertTrue((SPLUNK / "deployment-apps" / app).is_dir())

    def test_dashboards_use_defined_sources_and_panels(self):
        for path in (SPLUNK / "dashboards").glob("*.json"):
            board = json.loads(path.read_text(encoding="utf-8"))
            with self.subTest(dashboard=path.name):
                for panel in board["visualizations"].values():
                    self.assertIn(panel["dataSources"]["primary"], board["dataSources"])
                placed = {block["item"] for block in board["layout"]["structure"]}
                self.assertEqual(placed, set(board["visualizations"]))


class SuricataRules(unittest.TestCase):
    def test_rule_ids_are_unique_and_in_the_local_range(self):
        rules = (ROOT / "detections/suricata/local.rules").read_text(encoding="utf-8")
        sids = [int(sid) for sid in re.findall(r"\bsid:(\d+);", rules)]
        self.assertTrue(sids)
        self.assertEqual(len(sids), len(set(sids)))
        self.assertTrue(all(1000000 <= sid for sid in sids))

    def test_install_script_writes_the_rule_kept_in_the_repo(self):
        rule = (ROOT / "detections/suricata/local.rules").read_text(encoding="utf-8").strip()
        self.assertIn(rule, (LINUX / "install-suricata.sh").read_text(encoding="utf-8"))


class ScriptIndex(unittest.TestCase):
    def test_every_script_is_listed_in_the_index(self):
        index = (ROOT / "scripts/README.md").read_text(encoding="utf-8")
        for path in (ROOT / "scripts").rglob("*"):
            if path.suffix in (".sh", ".ps1", ".py", ".ios"):
                with self.subTest(script=path.name):
                    self.assertIn(path.relative_to(ROOT / "scripts").as_posix(), index)


if __name__ == "__main__":
    unittest.main()
