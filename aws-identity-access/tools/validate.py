#!/usr/bin/env python3
"""Governed-configuration validator for aws-identity-access.

Checks (codes):
  E-YML          file does not parse as YAML
  E-SCHEMA       file violates its JSON Schema (schemas/ routing table)
  E-NAME         path/filename disagrees with governed configuration
  E-INV-UNKNOWN  reference to an account/OU name absent from the organization inventory
  W-INV-DEFERRED reference to a status:requested account — VALID, deployment-deferred (RD-08)
  E-REGION       Region not in the organization inventory's enabled_regions
  E-REF          cross-file reference does not resolve
  W-REF-CMP      customer-managed policy not defined in any account (deployment prerequisite)
  E-NS-RESERVED  resource name in a runtime-owned reserved namespace
  E-EXCL         configuration represents an AWS-owned/generated principal
  E-ID-LITERAL   raw 12-digit account ID in downstream configuration (RD-06)
  E-EXP-EXPIRED  review_date has passed — recertification lapsed
  E-TRUST-SOURCE malformed cross-account trust source
  E-TRUST-WILDCARD OIDC subject pattern begins with a wildcard
  E-DUP          duplicate (permission_set, principal) pair in one file
  E-POLICY-WIDE  Allow */* statement outside configuration/boundaries/

Exit code 1 if any errors; warnings never fail the build.
Deferred references are reported as "deferred", never "invalid" (RD-08).
"""

import argparse
import datetime
import fnmatch
import re
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent
TODAY = datetime.date.today()
ID_RE = re.compile(r"(?<![0-9])[0-9]{12}(?![0-9])")


def normalize(value):
    """YAML parses bare 2027-02-28 as a date object; governed configuration
    treats dates as ISO strings, so normalize before schema checking."""
    if isinstance(value, datetime.date):
        return value.isoformat()
    if isinstance(value, dict):
        return {k: normalize(v) for k, v in value.items()}
    if isinstance(value, list):
        return [normalize(v) for v in value]
    return value

# ---------------------------------------------------------------- schema mini-evaluator

_TYPES = {
    "object": dict, "array": list, "string": str,
    "boolean": bool, "null": type(None),
}


def _type_ok(value, tname):
    if tname == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if tname == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    return isinstance(value, _TYPES[tname])


def check_schema(value, schema, path="$"):
    """Validate value against a draft-2020-12 subset. Returns list of messages."""
    errs = []
    if "const" in schema:
        if value != schema["const"]:
            errs.append(f"{path}: expected {schema['const']!r}")
            return errs
    if "enum" in schema and value not in schema["enum"]:
        errs.append(f"{path}: {value!r} not one of {schema['enum']}")
        return errs
    if "type" in schema:
        types = schema["type"] if isinstance(schema["type"], list) else [schema["type"]]
        if not any(_type_ok(value, t) for t in types):
            errs.append(f"{path}: expected type {types}, got {type(value).__name__}")
            return errs
    if isinstance(value, str):
        if "pattern" in schema and not re.search(schema["pattern"], value):
            errs.append(f"{path}: {value!r} does not match {schema['pattern']!r}")
        if "minLength" in schema and len(value) < schema["minLength"]:
            errs.append(f"{path}: shorter than minLength {schema['minLength']}")
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "minimum" in schema and value < schema["minimum"]:
            errs.append(f"{path}: below minimum {schema['minimum']}")
        if "maximum" in schema and value > schema["maximum"]:
            errs.append(f"{path}: above maximum {schema['maximum']}")
    if isinstance(value, list):
        if "minItems" in schema and len(value) < schema["minItems"]:
            errs.append(f"{path}: fewer than {schema['minItems']} items")
        if "maxItems" in schema and len(value) > schema["maxItems"]:
            errs.append(f"{path}: more than {schema['maxItems']} items")
        if "items" in schema:
            for i, item in enumerate(value):
                errs += check_schema(item, schema["items"], f"{path}[{i}]")
    if isinstance(value, dict):
        for req in schema.get("required", []):
            if req not in value:
                errs.append(f"{path}: missing required property {req!r}")
        props = schema.get("properties", {})
        for key, val in value.items():
            if key in props:
                errs += check_schema(val, props[key], f"{path}.{key}")
            elif schema.get("additionalProperties") is False:
                errs.append(f"{path}: unexpected property {key!r}")
    for sub in schema.get("allOf", []):
        if "if" in sub:
            if not check_schema(value, sub["if"], path):
                if "then" in sub:
                    errs += check_schema(value, sub["then"], path)
        else:
            errs += check_schema(value, sub, path)
    return errs

# ---------------------------------------------------------------- routing

ROUTES = [
    (re.compile(r"^configuration/defaults\.yml$"), "defaults"),
    (re.compile(r"^configuration/identity-center/configuration/instance\.yml$"), "instance"),
    (re.compile(r"^configuration/identity-center/identity-source/verification\.yml$"), "verification"),
    (re.compile(r"^configuration/identity-center/identity-source/[^/]+\.yml$"), "identity-source"),
    (re.compile(r"^configuration/identity-center/groups/[^/]+\.yml$"), "group"),
    (re.compile(r"^configuration/identity-center/permission-sets/[^/]+\.yml$"), "permission-set"),
    (re.compile(r"^configuration/identity-center/assignments/[^/]+/[^/]+\.yml$"), "assignment"),
    (re.compile(r"^configuration/trust-profiles/[^/]+\.yml$"), "trust-profile"),
    (re.compile(r"^configuration/boundaries/[^/]+\.yml$"), "policy"),
    (re.compile(r"^configuration/accounts/[^/]+/roles/[^/]+\.yml$"), "role"),
    (re.compile(r"^configuration/accounts/[^/]+/policies/[^/]+\.yml$"), "policy"),
    (re.compile(r"^configuration/accounts/[^/]+/users/[^/]+\.yml$"), "iam-user"),
    (re.compile(r"^configuration/accounts/[^/]+/groups/[^/]+\.yml$"), "iam-group"),
    (re.compile(r"^governance/runtime-mutations/[^/]+\.yml$"), "runtime-mutation"),
]


def route(rel):
    for rx, kind in ROUTES:
        if rx.match(rel):
            return kind
    return None

# ---------------------------------------------------------------- validator


class Validator:
    def __init__(self, repo):
        self.repo = Path(repo)
        self.errors, self.warnings = [], []
        self.schemas = {
            p.name.replace(".schema.yml", ""): yaml.safe_load(p.read_text(encoding="utf-8"))
            for p in (self.repo / "schemas").glob("*.schema.yml")
        }
        inv = yaml.safe_load(
            (self.repo / "inventory/organization-inventory.fixture.yml").read_text(encoding="utf-8"))
        self.accounts = {a["account_name"]: a for a in inv["accounts"]}
        self.ous = set(inv["ous"])
        self.regions = set(inv["enabled_regions"])
        defaults = yaml.safe_load(
            (self.repo / "configuration/defaults.yml").read_text(encoding="utf-8"))
        self.reserved_ps = defaults.get("reserved_namespaces", {}).get("permission_sets", [])
        self.excluded_roles = defaults.get("excluded_role_patterns", [])

    def err(self, code, rel, msg):
        self.errors.append(f"ERROR {code} {rel} — {msg}")

    def warn(self, code, rel, msg):
        self.warnings.append(f"WARN  {code} {rel} — {msg}")

    # -- reference helpers ------------------------------------------------
    def exists(self, rel):
        return (self.repo / rel).is_file()

    def check_account_ref(self, name, rel, what="account"):
        acct = self.accounts.get(name)
        if acct is None:
            self.err("E-INV-UNKNOWN", rel,
                     f"{what} '{name}' is not in the organization inventory")
        elif acct["status"] == "requested":
            self.warn("W-INV-DEFERRED", rel,
                      f"{what} '{name}' is deferred (status: requested) — valid; "
                      "deployment omitted until the account_id write-back merges")

    def check_review_date(self, value, rel, where):
        try:
            due = datetime.date.fromisoformat(str(value))
        except ValueError:
            return
        if due < TODAY:
            self.err("E-EXP-EXPIRED", rel,
                     f"{where} review_date {value} has passed — recertification lapsed")

    # -- per-kind checks --------------------------------------------------
    def validate_file(self, path, rel):
        raw = path.read_text(encoding="utf-8")
        try:
            data = normalize(yaml.safe_load(raw))
        except yaml.YAMLError as e:
            self.err("E-YML", rel, str(e).splitlines()[0])
            return
        kind = route(rel)
        if kind is None:
            self.warn("W-UNROUTED", rel, "no schema route for this path")
            return

        # raw-text scan: copied account IDs (fixture and external ids exempt)
        for line in raw.splitlines():
            if "external_account_id" in line or line.lstrip().startswith("#"):
                continue
            if ID_RE.search(line):
                self.err("E-ID-LITERAL", rel,
                         f"raw 12-digit account ID in configuration: {line.strip()!r}")
                break

        if kind == "runtime-mutation":
            return  # canonical schema owned by aws-organization-governance

        schema = self.schemas.get(kind)
        for m in check_schema(data, schema):
            self.err("E-SCHEMA", rel, m)

        stem = path.stem
        parts = rel.split("/")

        if isinstance(data, dict) and "name" in data and kind != "assignment":
            if data["name"] != stem:
                self.err("E-NAME", rel,
                         f"filename '{stem}' != name '{data['name']}'")

        if not isinstance(data, dict):
            return

        if kind == "assignment":
            self.check_assignment(data, rel, stem, parts)
        elif kind == "role":
            self.check_role(data, rel, parts)
        elif kind == "permission-set":
            self.check_permission_set(data, rel)
        elif kind == "trust-profile":
            self.check_trust_profile(data, rel)
        elif kind == "policy":
            self.check_policy(data, rel)
        elif kind == "iam-user":
            self.check_iam_user(data, rel, parts)
        elif kind == "iam-group":
            self.check_iam_group(data, rel, parts)
        elif kind == "instance":
            for region in [data.get("primary_region")] + list(data.get("additional_regions", [])):
                if region and region not in self.regions:
                    self.err("E-REGION", rel, f"'{region}' not in enabled_regions")

        # account directory must itself be an inventory name
        if len(parts) > 2 and parts[0] == "configuration" and parts[1] == "accounts":
            self.check_account_ref(parts[2], rel, "account directory")

    def check_assignment(self, data, rel, stem, parts):
        ou_dir = parts[-2] if len(parts) >= 2 else None
        if data.get("ou") != ou_dir:
            self.err("E-NAME", rel, f"directory '{ou_dir}' != ou '{data.get('ou')}'")
        if data.get("ou") and data["ou"] not in self.ous:
            self.err("E-INV-UNKNOWN", rel,
                     f"OU '{data['ou']}' is not in the organization inventory")
        scope = data.get("scope")
        if scope == "account":
            if data.get("account") != stem:
                self.err("E-NAME", rel,
                         f"filename '{stem}' != account '{data.get('account')}'")
            if data.get("account"):
                self.check_account_ref(data["account"], rel)
        elif scope in ("accounts", "ou"):
            if not stem.startswith("_"):
                self.err("E-NAME", rel,
                         f"scope '{scope}' files must use the '_' filename prefix")
            for name in data.get("accounts", []) or []:
                self.check_account_ref(name, rel)
        seen = set()
        for i, a in enumerate(data.get("assignments", []) or []):
            if not isinstance(a, dict):
                continue
            ps = a.get("permission_set")
            if ps and not self.exists(f"configuration/identity-center/permission-sets/{ps}.yml"):
                self.err("E-REF", rel, f"permission_set '{ps}' does not resolve")
            principal = a.get("principal")
            if a.get("principal_type") == "GROUP" and principal:
                if not self.exists(f"configuration/identity-center/groups/{principal}.yml"):
                    self.err("E-REF", rel, f"group principal '{principal}' does not resolve")
            if a.get("principal_type") == "USER" and principal and "@" not in principal:
                self.err("E-REF", rel,
                         f"USER principal '{principal}' is not a sign-in identifier")
            pair = (ps, principal)
            if pair in seen:
                self.err("E-DUP", rel, f"duplicate assignment {pair}")
            seen.add(pair)
            if isinstance(a.get("exception"), dict) and "review_date" in a["exception"]:
                self.check_review_date(a["exception"]["review_date"], rel,
                                       f"assignments[{i}].exception")

    def check_role(self, data, rel, parts):
        account = parts[2]
        name = data.get("name", "")
        for pat in self.excluded_roles:
            if fnmatch.fnmatch(name, pat):
                self.err("E-EXCL", rel,
                         f"role '{name}' matches excluded AWS-owned pattern '{pat}'")
        tp = data.get("trust_profile")
        if tp and not self.exists(f"configuration/trust-profiles/{tp}.yml"):
            self.err("E-REF", rel, f"trust_profile '{tp}' does not resolve")
        pb = data.get("permission_boundary")
        if isinstance(pb, str) and not self.exists(f"configuration/boundaries/{pb}.yml"):
            self.err("E-REF", rel, f"permission_boundary '{pb}' does not resolve")
        for pol in (data.get("policies") or {}).get("inline", []) or []:
            if not self.exists(f"configuration/accounts/{account}/policies/{pol}.yml"):
                self.err("E-REF", rel,
                         f"inline policy '{pol}' not in accounts/{account}/policies/")
        be = data.get("boundary_exception")
        if isinstance(be, dict) and "review_date" in be:
            self.check_review_date(be["review_date"], rel, "boundary_exception")

    def check_permission_set(self, data, rel):
        name = data.get("name", "")
        for pat in self.reserved_ps:
            if fnmatch.fnmatch(name.lower(), pat.lower()):
                self.err("E-NS-RESERVED", rel,
                         f"permission set '{name}' is in the runtime-owned namespace '{pat}'")
        pb = data.get("permission_boundary")
        if isinstance(pb, str) and not pb.startswith("arn:aws:iam::aws:policy/"):
            if not self.exists(f"configuration/boundaries/{pb}.yml"):
                self.err("E-REF", rel, f"permission_boundary '{pb}' does not resolve")
        for cmp_ in data.get("customer_managed_policies", []) or []:
            pol = cmp_.get("name")
            hits = list(self.repo.glob(f"configuration/accounts/*/policies/{pol}.yml"))
            if not hits:
                self.warn("W-REF-CMP", rel,
                          f"customer-managed policy '{pol}' is not defined in any account "
                          "(deployment prerequisite in every assigned account)")

    def check_trust_profile(self, data, rel):
        trust = data.get("trust") or {}
        for i, src in enumerate(trust.get("sources", []) or []):
            if not isinstance(src, dict):
                continue
            has_int, has_ext = "account" in src, "external_account_id" in src
            if has_int == has_ext:  # neither, or both
                self.err("E-TRUST-SOURCE", rel,
                         f"sources[{i}] needs exactly one of account | external_account_id")
                continue
            if has_int:
                self.check_account_ref(src["account"], rel, "trust source account")
                role = src.get("role")
                if role:
                    hits = list(self.repo.glob(
                        f"configuration/accounts/{src['account']}/roles/{role}.yml"))
                    if not hits:
                        self.err("E-REF", rel,
                                 f"sources[{i}] role '{role}' not defined in "
                                 f"accounts/{src['account']}/roles/")
            if has_ext and not src.get("external_id"):
                self.err("E-TRUST-SOURCE", rel,
                         f"sources[{i}] external_account_id requires external_id")
        for i, subj in enumerate(trust.get("subject_patterns", []) or []):
            if isinstance(subj, str) and subj.startswith("*"):
                self.err("E-TRUST-WILDCARD", rel,
                         f"subject_patterns[{i}] begins with a wildcard")

    def check_policy(self, data, rel):
        if rel.startswith("configuration/boundaries/"):
            return  # the wide Allow is the legitimate boundary shape
        doc = data.get("document") or {}
        for i, st in enumerate(doc.get("Statement", []) or []):
            if not isinstance(st, dict) or st.get("Effect") != "Allow":
                continue
            action = st.get("Action")
            resource = st.get("Resource")
            wide_a = action == "*" or (isinstance(action, list) and "*" in action)
            wide_r = resource == "*" or (isinstance(resource, list) and "*" in resource)
            if wide_a and wide_r:
                self.err("E-POLICY-WIDE", rel,
                         f"Statement[{i}] allows */* — legitimate only in a boundary")

    def check_iam_user(self, data, rel, parts):
        account = parts[2]
        if "review_date" in data:
            self.check_review_date(data["review_date"], rel, "user")
        pb = data.get("permission_boundary")
        if isinstance(pb, str) and not self.exists(f"configuration/boundaries/{pb}.yml"):
            self.err("E-REF", rel, f"permission_boundary '{pb}' does not resolve")
        for pol in (data.get("policies") or {}).get("inline", []) or []:
            if not self.exists(f"configuration/accounts/{account}/policies/{pol}.yml"):
                self.err("E-REF", rel,
                         f"inline policy '{pol}' not in accounts/{account}/policies/")

    def check_iam_group(self, data, rel, parts):
        account = parts[2]
        if "review_date" in data:
            self.check_review_date(data["review_date"], rel, "group")
        for member in data.get("members", []) or []:
            if not self.exists(f"configuration/accounts/{account}/users/{member}.yml"):
                self.err("E-REF", rel,
                         f"member '{member}' not in accounts/{account}/users/")
        for pol in (data.get("policies") or {}).get("inline", []) or []:
            if not self.exists(f"configuration/accounts/{account}/policies/{pol}.yml"):
                self.err("E-REF", rel,
                         f"inline policy '{pol}' not in accounts/{account}/policies/")

    # -- entry points ------------------------------------------------------
    def run_tree(self):
        for base in ("configuration", "governance"):
            for path in sorted((self.repo / base).rglob("*.yml")):
                rel = path.relative_to(self.repo).as_posix()
                self.validate_file(path, rel)

    def run_single(self, path):
        path = Path(path).resolve()
        rel = path.relative_to(self.repo).as_posix()
        logical = rel
        if logical.startswith("examples/invalid/"):
            logical = logical[len("examples/invalid/"):]
        self.validate_file(path, logical)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=str(REPO))
    ap.add_argument("--file", action="append", default=[],
                    help="validate specific file(s) instead of the whole tree")
    args = ap.parse_args()
    v = Validator(args.root)
    if args.file:
        for f in args.file:
            v.run_single(f)
    else:
        v.run_tree()
    for line in v.errors + v.warnings:
        print(line)
    print(f"-- {len(v.errors)} error(s), {len(v.warnings)} warning(s)")
    sys.exit(1 if v.errors else 0)


if __name__ == "__main__":
    main()
