import json
import tempfile
import unittest
from pathlib import Path
from validate_metadata import validate_directory, validate_file

CID = "bafy" + "a" * 55

def metadata(token_id=1, aura=True):
    attributes = [
        {"trait_type": "Head Features", "value": "Halo"},
        {"trait_type": "Eyes", "value": "Moonlit"},
        {"trait_type": "Face", "value": "Normal"},
        {"trait_type": "Background", "value": "Blue"},
        {"trait_type": "Body Type", "value": "Bones"},
        {"trait_type": "Accessory", "value": "None"},
    ]
    if aura:
        attributes.append({"trait_type": "Aura", "value": "Star Mist"})
    return {
        "name": f"Moonlight Beast #{token_id}",
        "description": "A mythic digital creature.",
        "image": f"ipfs://{CID}/HaloBonesBlueMoonlightBeast.png",
        "attributes": attributes,
    }

class MetadataValidationTests(unittest.TestCase):
    def write(self, directory, filename, data):
        path = directory / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def test_valid_single_token_file_with_aura(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(validate_file(self.write(Path(tmp), "1.json", metadata())), [])

    def test_valid_single_token_file_without_aura(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(validate_file(self.write(Path(tmp), "2.json", metadata(2, False))), [])

    def test_valid_collection_array_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.write(Path(tmp), "collection.json", [metadata(1), metadata(2, False)])
            self.assertEqual(validate_file(path), [])

    def test_wrong_trait_order_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = metadata()
            data["attributes"][0], data["attributes"][1] = data["attributes"][1], data["attributes"][0]
            self.assertTrue(any("trait order" in e for e in validate_file(self.write(Path(tmp), "1.json", data))))

    def test_missing_required_trait_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = metadata()
            data["attributes"] = data["attributes"][1:]
            self.assertTrue(any("missing required trait" in e for e in validate_file(self.write(Path(tmp), "1.json", data))))

    def test_placeholder_ipfs_uri_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = metadata()
            data["image"] = "ipfs://YOUR_CID_HERE/image.png"
            self.assertTrue(any("IPFS CID" in e for e in validate_file(self.write(Path(tmp), "1.json", data))))

    def test_duplicate_ids_inside_collection_array_are_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.write(Path(tmp), "collection.json", [metadata(1), metadata(1)])
            errors, count = validate_directory(Path(tmp))
            self.assertEqual(count, 1)
            self.assertTrue(any("duplicate Token ID" in e for e in errors))

    def test_duplicate_token_ids_across_files_are_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write(root, "1.json", metadata())
            self.write(root, "nested/1.json", metadata())
            errors, count = validate_directory(root)
            self.assertEqual(count, 2)
            self.assertTrue(any("duplicate Token ID" in e for e in errors))

    def test_token_id_outside_supply_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertTrue(any("outside 1..9999" in e for e in validate_file(self.write(Path(tmp), "10000.json", metadata(10000)))))

    def test_name_token_id_mismatch_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertTrue(any("name suffix" in e for e in validate_file(self.write(Path(tmp), "1.json", metadata(2)))))

    def test_malformed_token_id_values_are_rejected_in_collection_array(self):
        for malformed in (True, 1.5, "1", None):
            with self.subTest(malformed=malformed):
                with tempfile.TemporaryDirectory() as tmp:
                    data = metadata()
                    data["token_id"] = malformed
                    errors = validate_file(self.write(Path(tmp), "collection.json", [data]))
                    self.assertTrue(any("token_id must be an integer" in error for error in errors))

if __name__ == "__main__":
    unittest.main()
