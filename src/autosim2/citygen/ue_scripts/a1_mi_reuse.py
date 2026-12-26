"""Optional MI reuse for the serialized A1 final build.

Create one Cache after importing assets. Consult hit() *after* the normal
parent selection, call saved() only on a successful MI save, then remember()
after map validation and a1_imports.remember(). A cold index builds normally.
"""
from hashlib import sha256
from inspect import getsource
import json
import os
from pathlib import Path


BASE = "/Game/CityGen/A1/"
FIELDS = {"BaseTexture": "texture_id", "NormalTexture": "normal_texture_id",
          "RoughnessTexture": "roughness_texture_id", "Mineral": "detail_id",
          "MineralNormal": "detail_normal_id"}


def _hash(value):
    return sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()


def _read(path):
    try:
        data = json.loads(path.read_text("utf8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _ref(asset):
    return asset.get_path_name().split(".", 1)[0]


class Cache:
    def __init__(self, ue, kit, scene, reuse, imports):
        self.ue, self.imports = ue, imports
        self.index = imports.INDEX.with_name("A1-mi-v1.json")
        self.materials = scene["materials"]
        self.reused = (reuse or {}).get("textures", {})
        self.pending, self.parents, self.old = {}, {}, {}
        self.hits = 0
        self.enabled = False
        if (kit.BASE_CONTENT_ROOT + "/" != BASE or os.getenv("AS2_REPLAY") == "1"
                or os.getenv("AS2_MI_DISABLE") == "1"):
            return
        try:
            self.recipe = _hash([ue.SystemLibrary.get_engine_version(),
                                 imports.digest(Path(__file__)),
                                 getsource(kit.build_material_instances),
                                 getsource(kit.ensure_master_materials),
                                 getsource(kit.srgb_to_linear)])
            self.dirty = self._dirty()
            self.textures = _read(imports.INDEX)
            if reuse and os.getenv("AS2_REIMPORT_ALL") != "1":
                self.old = _read(self.index)
            self.enabled = True
        except Exception as error:
            ue.log_warning("AS2_MI_REUSE disabled: " + str(error))

    def _dirty(self):
        return {_ref(p) for p in self.ue.EditorLoadingAndSavingUtils.get_dirty_content_packages()}

    def _package(self, ref):
        if ref in self.dirty or not ref.startswith(BASE) or ".." in ref:
            raise ValueError("Unverified package " + ref)
        return self.imports.digest(self.imports.CONTENT / (ref[len(BASE):] + ".uasset"))

    def _master(self, parent):
        ref = _ref(parent)
        if not ref.startswith(BASE + "MasterMaterials/"):
            raise ValueError("Unexpected master " + ref)
        if ref not in self.parents:
            mel = self.ue.MaterialEditingLibrary
            defaults = {}
            for name in mel.get_texture_parameter_names(parent):
                tex = mel.get_material_default_texture_parameter_value(parent, name)
                if tex:
                    path = _ref(tex)
                    defaults[str(name)] = [path, None if path.startswith("/Engine/") else self._package(path)]
            self.parents[ref] = _hash([ref, self._package(ref), defaults])
        return self.parents[ref]

    def _record(self, mid, mi, parent, lookup):
        ref = BASE + "Materials/final/MI_final_" + mid
        if (not isinstance(mi, self.ue.MaterialInstanceConstant) or _ref(mi) != ref
                or _ref(mi.get_editor_property("parent")) != _ref(parent)):
            return None
        spec = self.materials[mid]
        deps = {}
        for param, field in FIELDS.items():
            tid = spec.get(field)
            if not tid:
                continue
            key = "Textures/T_" + tid
            fingerprint = self.textures.get(key)
            if (not isinstance(fingerprint, list) or len(fingerprint) != 3
                    or BASE + key in self.dirty or (lookup and tid not in self.reused)):
                return None
            tex = self.ue.MaterialEditingLibrary.get_material_instance_texture_parameter_value(mi, param)
            if not tex or _ref(tex) != BASE + key:
                return None
            deps[param] = fingerprint
        return _hash([self.recipe, ref, spec, self._package(ref), self._master(parent), deps])

    def hit(self, mid, mi, parent):
        if not self.enabled or not mi or not self.old.get(mid):
            return False
        try:
            if self._record(mid, mi, parent, True) == self.old[mid]:
                self.pending[mid] = (mi, parent, self.old[mid])
                self.hits += 1
                return True
        except Exception:
            pass  # Any unverified input follows the original builder.
        return False

    def saved(self, mid, mi, parent):
        if self.enabled:
            self.pending[mid] = (mi, parent, None)

    def remember(self):
        if not self.enabled:
            return
        try:
            self.dirty = self._dirty()
            self.textures = _read(self.imports.INDEX)
            self.parents.clear()
            records = {}
            first_error = None
            for mid, (mi, parent, previous) in self.pending.items():
                try:
                    stamp = self._record(mid, mi, parent, False)
                    if stamp and (previous is None or stamp == previous):
                        records[mid] = stamp
                except Exception as error:
                    first_error = first_error or str(error)
            if first_error:
                self.ue.log_warning("AS2_MI_REUSE unverified package: " + first_error)
            tmp = self.index.with_suffix(".tmp")
            tmp.write_text(json.dumps(records, sort_keys=True), encoding="utf8")
            tmp.replace(self.index)
            self.ue.log("AS2_MI_REUSE hit=%d built=%d recorded=%d" %
                        (self.hits, len(self.materials) - self.hits, len(records)))
        except Exception as error:
            self.ue.log_warning("AS2_MI_REUSE no index written: " + str(error))
